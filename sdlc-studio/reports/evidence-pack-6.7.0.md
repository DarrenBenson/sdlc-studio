# Evidence pack: release 6.7.0

evidence_schema: 1.11

Built by `release_cut.py evidence-pack` from the records committed at `7e102ecff98b`, over the signed reports RPT0064, RPT0065, RPT0066, RPT0067, RPT0068. Uncommitted edits and the tool's local state are not read.

Passed criteria are each unit's ticked criteria and their Verify lines, as its committed file holds them. A verify run is recorded only in local state, which is not a committed record, so this pack does not read one.

An independent review is the latest verdict of each reviewing seat whose reviewer is not the unit's recorded author, never a self-review or a unit closed before the review gate.

Changes are grouped by the `Risk-class` their committed file records, high first, then elevated, then standard; a unit whose file records none is listed under standard and says so. A high-risk change states its second seat's verdict on a line of its own, or that none is recorded.

## Elevated-risk changes

### US1448: Fix LC-061's recorded paths or retire the lesson

- What changed: Fix LC-061's recorded paths or retire the lesson (2 points).
- Criteria passed:
  - AC1: Both recorded hit paths are fixed and pinned Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_issue_triage.py`
  - AC2: No check is added that retires nothing Verify: `manual read the diff: no new gate lane, refusal or baseline entry`
  - AC3: LC-061 leaves the graduating state Verify: `shell python3 .claude/skills/sdlc-studio/scripts/lessons.py classes | grep -E "^LC-061 +graduated "`
- Independent review: qa-seat-US1448-claude (qa) APPROVE (2026-12-16).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0733, on 2026-12-16 over fingerprint 38a0f2b268cdf87a.
- Report: RPT0064.

### US1449: status.py dashboard prints the Visual Dashboard layout with the values pillars computes, and status routes to it

- What changed: status.py dashboard prints the Visual Dashboard layout with the values pillars computes, and status routes to it (3 points).
- Criteria passed:
  - AC1: Given a fixture tree with a PRD, a TRD, a TSD, personas, epics, stories, bugs and a review file, when `status.py dashboard` runs, then it exits 0 and prints the help/status.md Visual Dashboard layout: the SDLC STATUS banner, then REQUIREMENTS, CODE, TESTS, REVIEWS, BUGS / BACKLOG and NEXT STEPS in that order, each figure (epic and story totals and percentages, PRD, personas, TRD, TSD, test-spec count, stories with unverified ACs, open, fixed and total bugs, review files and latest, discovery and delivery backlog counts) equal to the value `status.py pillars --format json` returns on the same tree. Fails on: a section missing or out of order, or any printed figure that differs from the JSON Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_status_dashboard.py::DashboardRenderTests::test_dashboard_prints_every_section_with_the_pillars_values`
  - AC2: Given the same tree with a run open, when the dashboard prints, then the run line `status.py pillars` prints heads it, and the CODE section states that lint, type-check and coverage are run live (the `code.note` pillars returns) instead of printing a lint verdict, a TODO count or a coverage bar, which pillars does not compute. Fails on: a missing run line, or a figure on the page that no pillars key holds Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_status_dashboard.py::DashboardRenderTests::test_dashboard_invents_no_figure_pillars_does_not_compute`
  - AC3: Given a directory with no sdlc-studio tree, when `status.py dashboard` runs, then it exits 0 and prints every section with zero or `no` values, and NEXT STEPS names the rung `status.py hint` returns for that tree. Fails on: a traceback, a non-zero exit, or a section left out Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_status_dashboard.py::DashboardRenderTests::test_dashboard_on_an_empty_tree_prints_every_section`
  - AC4: Given the skill's routing for `/sdlc-studio status`, when an agent reads help/status.md, then it is told to run `status.py dashboard` and relay the printed text as it stands, the old instruction to render the dashboard from `pillars --format json` is gone, and `status.py --help` and the module docstring list `dashboard` (the JSON forms kept for tools). Fails on: help/status.md still telling the agent to lay the dashboard out from JSON, or `dashboard` absent from `--help` Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_status_dashboard.py::DashboardRoutingTests::test_status_help_routes_to_the_rendered_dashboard`
- Independent review: qa-seat-US1449-claude (qa) APPROVE (2026-12-16).
- Known issues:
  - unpriced (close gap): US1449: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units US1449 --agent A`.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0733, on 2026-12-16 over fingerprint 5433543f9a26a5bf.
- Report: RPT0065.

### US1450: The dashboard's suggested step names the skill command first and the script form second

- What changed: The dashboard's suggested step names the skill command first and the script form second (2 points).
- Criteria passed:
  - AC1: Given a tree with a closed run awaiting its signature (a tracked run record `run_state.awaiting_signature` returns), when `status.py dashboard` runs, then NEXT STEPS carries the signing step as `/sdlc-studio sprint sign "<the operator who signs>"` with the script form `sprint.py sign "<the operator who signs>"` after it on the same line, the skill form first. Fails on: the script form first, the script form alone, or no signing step Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_status_dashboard.py::DashboardSuggestedStepTests::test_signing_step_names_the_skill_command_before_the_script`
  - AC2: Given any tree, when the dashboard prints its SUGGESTED line, then it names `/sdlc-studio <next_command>` for the same rung `status.py hint --format json` returns, and for a rung with no script form (`tsd` on a tree with no TSD) no script form is printed beside it. Fails on: a suggestion that disagrees with `hint`, a line led by a `.py` form, or a script form invented for a skill-only step Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_status_dashboard.py::DashboardSuggestedStepTests::test_suggested_step_agrees_with_hint_and_leads_with_the_skill_command`
  - AC3: Given help/hint.md, when it is read, then it states that a suggested step names the skill command first and the script form second, and every example in it that shows both forms shows the skill form first. Fails on: no such statement, or an example with the script form first Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_status_dashboard.py::DashboardSuggestedStepTests::test_hint_help_states_skill_form_first`
- Independent review: qa-seat-US1450-claude (qa) APPROVE (2026-12-16).
- Known issues:
  - unpriced (close gap): US1450: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units US1450 --agent A`.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0733, on 2026-12-16 over fingerprint 5433543f9a26a5bf.
- Report: RPT0065.

### US1451: Every status JSON form names the template that renders it and the command that renders it

- What changed: Every status JSON form names the template that renders it and the command that renders it (1 point).
- Criteria passed:
  - AC1: Given a fixture tree, when `status.py pillars --format json` and `status.py hint --format json` print, then each object's last key is `rendered_by`, holding `template: "help/status.md#visual-dashboard"`, `command: "/sdlc-studio status"` and `script: "status.py dashboard"`, and the anchor resolves to the Visual Dashboard heading in help/status.md. Fails on: no pointer, a pointer that is not the last key, or an anchor that resolves to no heading Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_status.py::JsonRenderPointerTests::test_pillars_and_hint_json_end_with_the_template_pointer`
  - AC2: Given the same tree, when those two forms print, then every key they printed before (pillars: `generated_at` to `backlogs`; hint: `next_command`, `reason`, `discovery`) is present with the value it had, and the `points`, `backlog`, `tranche` and `triage-metrics` JSON forms, which no template renders, carry no `rendered_by` key. Fails on: a removed or renamed key, a changed value, or a pointer on a form no template renders Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_status.py::JsonRenderPointerTests::test_pointer_is_additive_and_only_on_rendered_forms`
  - AC3: Given help/status.md and help/hint.md, when their deterministic-helper notes are read, then each names the `rendered_by` key and `status.py dashboard` as the form an agent relays. Fails on: either page still describing the JSON as the thing to render Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_status.py::JsonRenderPointerTests::test_help_pages_name_the_pointer_and_the_rendered_form`
- Independent review: qa-seat-US1451-claude (qa) APPROVE (2026-12-16).
- Known issues:
  - unpriced (close gap): US1451: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units US1451 --agent A`.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0733, on 2026-12-16 over fingerprint 5433543f9a26a5bf.
- Report: RPT0065.

### US1452: dashboard --brief prints the documented one-line summary from the same renderer

- What changed: dashboard --brief prints the documented one-line summary from the same renderer (1 point).
- Criteria passed:
  - AC1: Given a populated fixture tree and an empty one, when `status.py dashboard --brief` runs, then it exits 0 and prints exactly one line, byte-identical to `status.py --brief` and `status.py pillars --brief` on the same tree. Fails on: more than one line, or any difference between the three forms Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_status_brief.py::DashboardBriefTests::test_dashboard_brief_is_the_same_one_line_as_the_other_brief_forms`
  - AC2: Given the three brief forms, when the dashboard renderer's one-line form is replaced in the test, then all three print the replacement, so there is one formatter and not two. Fails on: any brief form printing a line the renderer did not produce Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_status_brief.py::DashboardBriefTests::test_every_brief_form_comes_from_the_dashboard_renderer`
  - AC3: Given help/status.md's Brief Mode section, when it is read, then it names `status.py dashboard --brief` and `/sdlc-studio status --brief`, and its sample line has the fields, in the order, the renderer prints. Fails on: either form missing, or a sample field the renderer does not print Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_status_brief.py::DashboardBriefTests::test_help_brief_mode_names_the_dashboard_form_and_matches_it`
- Independent review: qa-seat-US1452-claude (qa) APPROVE (2026-12-16).
- Known issues:
  - unpriced (close gap): US1452: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units US1452 --agent A`.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0733, on 2026-12-16 over fingerprint 5433543f9a26a5bf.
- Report: RPT0065.

### US1453: status.py start prints one digest of owed review items, the dashboard, the hint, recalled lessons, the doctrine pointer and the drift count

- What changed: status.py start prints one digest of owed review items, the dashboard, the hint, recalled lessons, the doctrine pointer and the drift count (5 points).
- Criteria passed:
  - AC1: Given a fixture tree with sdlc-studio/reviews/LATEST.md holding a `## What is owed` section, project and skill lessons, Ready stories and one index drift, when `status.py start` runs, then it exits 0 and prints, each under its own heading and in this order: the owed items (the bullets of LATEST.md's What is owed section, as written), the rendered dashboard (the text `status.py dashboard` prints), the hint line, the recalled lessons (the top five live lessons `lessons.py rank --dry-run --limit 5` orders), a one-line pointer to `<skill>/reference-doctrine.md`, and the drift count `reconcile.py detect` reports (1). Fails on: a section missing or out of order, or a figure that differs from its source command Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_status_start.py::StartDigestTests::test_start_prints_every_section_from_its_source`
  - AC2: Given the same tree, when `status.py start` runs twice, then the two outputs are byte-identical and no tracked file changed (detect is not applied, the lessons ranking is not written). Fails on: any difference between the runs, or a tracked file written Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_status_start.py::StartDigestTests::test_start_is_rerunnable_and_writes_no_tracked_file`
  - AC3: Given a tree with no LATEST.md, no lessons, or no sdlc-studio directory, and separately a tree where reconcile detect fails, when `status.py start` runs, then each missing source is stated as absent by name (for example `no review digest at sdlc-studio/reviews/LATEST.md`), a failed detect is named as unreadable and never reported as 0 drift, and it exits 0. Fails on: a traceback, a section silently left out, or 0 drift printed for a detect that failed Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_status_start.py::StartDigestTests::test_start_names_each_missing_or_failed_source`
  - AC4: Given the skill, when `/sdlc-studio start` is looked up, then SKILL.md's Type Reference and help/help.md list it, help/start.md documents it with its script form `status.py start`, and `doc_coverage.check` reports no uncatalogued command and no missing help page. Fails on: a missing row or page, or a doc_coverage finding for `start` Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_status_start.py::StartCommandSurfaceTests::test_start_is_catalogued_with_a_help_page`
- Independent review: qa-seat-US1453-claude (qa) APPROVE (2026-12-16).
- Known issues:
  - unpriced (close gap): US1453: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units US1453 --agent A`.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0733, on 2026-12-16 over fingerprint 5433543f9a26a5bf.
- Report: RPT0065.

### US1454: start records its last run under sdlc-studio/.local and the dashboard names it as not run this session

- What changed: start records its last run under sdlc-studio/.local and the dashboard names it as not run this session (3 points).
- Criteria passed:
  - AC1: Given a fixture tree and session id S, when `status.py start` runs, then it writes `sdlc-studio/.local/start-last-run.json` holding S and the UTC time, and writes no other file. The session id is `SDLC_STUDIO_SESSION_ID` when set, else `CLAUDE_CODE_SESSION_ID`. Fails on: no record, a record outside `sdlc-studio/.local`, or any other file written Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_status_start.py::StartSessionRecordTests::test_start_records_its_session_and_time_under_local`
  - AC2: Given no record, or a record for another session id, when `status.py dashboard` renders under session S, then NEXT STEPS names `/sdlc-studio start` (script form `status.py start`) as not run this session; after `status.py start` runs under S the line is gone; and the `--brief` line is unchanged either way. Fails on: the line absent before the run, present after it, or added to the brief line Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_status_start.py::StartSessionRecordTests::test_dashboard_names_start_until_it_runs_this_session`
  - AC3: Given neither session variable is set, when the dashboard renders, then a record younger than 12 hours counts as this session and an older one shows the not-run line; and `status.py start` writes its record before it renders its own dashboard, so its output never carries the not-run line and two runs print the same. Fails on: a fresh record treated as not run, a stale one treated as run, or the not-run line inside start's own output Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_status_start.py::StartSessionRecordTests::test_without_a_session_id_a_twelve_hour_window_defines_the_session`
  - AC4: Given a record that is not valid JSON, when the dashboard renders, then it names start as not run and says the record could not be read, and exits 0. Fails on: a traceback, or a corrupt record read as a run this session Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_status_start.py::StartSessionRecordTests::test_an_unreadable_record_reads_as_not_run_and_is_named`
- Independent review: qa-seat-US1454-claude (qa) APPROVE (2026-12-16).
- Known issues:
  - unpriced (close gap): US1454: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units US1454 --agent A`.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0733, on 2026-12-16 over fingerprint 5433543f9a26a5bf.
- Report: RPT0065.

### US1455: The agent-instructions start-here list names the one start command in skill and script form

- What changed: The agent-instructions start-here list names the one start command in skill and script form (1 point).
- Criteria passed:
  - AC1: Given templates/agent-instructions.md, when its Operating doctrine section is read, then the start-here list is one step naming `/sdlc-studio start` and its script form `python3 <skill>/scripts/status.py start`, run before substantive work and again after any compaction or reset, the four separate steps are gone, and the template stays within its 5,000-character cap. Fails on: either form missing, the old four-step list still present, or the cap exceeded Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_agent_instructions_budget.py::AgentInstructionsBudgetTests::test_the_start_here_list_names_the_one_start_command`
  - AC2: Given a fresh project, when `init` writes its AGENTS.md, then the file carries that one step in both forms and `validate.py instructions` reports 0 errors, 0 warnings and 0 info (the doctrine, LATEST.md and compaction markers still present). Fails on: the step missing from the written file, or any validate finding Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_init.py::AgentInstructionsStartCommandTests::test_init_writes_the_start_command_and_still_validates`
- Independent review: qa-seat-US1455-claude (qa) APPROVE (2026-12-16).
- Known issues:
  - unpriced (close gap): US1455: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units US1455 --agent A`.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0733, on 2026-12-16 over fingerprint 5433543f9a26a5bf.
- Report: RPT0065.

### US1456: Lanes spawn the sdlc-builder and sdlc-reviewer agents, whose hand-backs are capped at about 120 words with the detail in the hand-in or verdict file

- What changed: Lanes spawn the sdlc-builder and sdlc-reviewer agents, whose hand-backs are capped at about 120 words with the detail in the hand-in or verdict file (2 points).
- Criteria passed:
  - AC1: The lane brief names the builder agent and caps its hand-back. Given a unit in an open run, when `sprint.py lane brief --units <id>` runs, then its closing commands end with one hand-back line that says to spawn the builder as `sdlc-builder` (`general-purpose` only on a harness with no agent config) and to hand back in at most three lines and about 120 words: the unit, the outcome and the hand-in path, with any further detail written to the hand-in files under `sdlc-studio/.local/lane/`, not returned. Fails on: a brief with no hand-back line, a line that does not name `sdlc-builder`, or one with no word cap or no destination for the detail Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_lane_brief_hand_back_checks.py::LaneBriefHandBackChecksTests::test_the_brief_names_the_builder_agent_and_caps_its_hand_back`
  - AC2: The review brief has the reviewer write the block and return three lines. Given a unit awaiting review, when `critic.py brief --unit <id> --seat qa` runs, with and without `--rejoinder`, then its verdict-file section tells the reviewer to write the VERDICT block to the verdict file it names and to return at most three lines and about 120 words: the unit, the verdict and the verdict file's path, naming `sdlc-reviewer` as the agent to spawn; the instruction to return the same block is gone, and `neutrality_violations` still passes on the section. Fails on: the brief still asking for the block to be returned, no word cap, or the section naming no agent Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_critic.py::BriefTests::test_the_reviewer_writes_the_block_and_returns_three_lines`
  - AC3: Both definitions cap the hand-back in words and say where the detail goes. Given `templates/agents/sdlc-builder.md` and `templates/agents/sdlc-reviewer.md` and this repository's copies under `.claude/agents/`, when each `## Hand-back` section is read, then beside the existing three-line cap it states at most about 120 words and names where the detail goes (the builder: the hand-in files; the reviewer: the verdict file), and each copy matches its template byte for byte. Fails on: either definition or either copy without the word cap or the detail's destination, or a copy differing from its template Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_agent_definitions.py::AgentDefinitionTests::test_the_hand_back_is_capped_in_words_and_names_where_the_detail_goes`
- Independent review: qa-seat-US1456-claude (qa) APPROVE (2026-12-16).
- Known issues:
  - unpriced (close gap): US1456: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units US1456 --agent A`.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0733, on 2026-12-16 over fingerprint 5433543f9a26a5bf.
- Report: RPT0065.

### US1457: `repo_map` writes a blast-radius note per unit naming its callers, entry points, shipped docs and pinning tests as path:line

- What changed: `repo_map` writes a blast-radius note per unit naming its callers, entry points, shipped docs and pinning tests as path:line (3 points).
- Criteria passed:
  - AC1: The note names callers, entry points, shipped docs and pinning tests as path:line. Given a fixture project with a built repo map and a unit whose Affects is `src/core.py`, where `src/cli.py` imports `core` and carries an `if __name__ == "__main__":` guard, a tracked markdown file outside `sdlc-studio/` names `core.py`, and a test file imports `core` or names `src/core.py` in its `test-census-subject` line, when `repo_map.py blast --unit <id>` runs, then it exits 0 and prints a note headed `Blast radius for <id>` with four labelled groups, Callers, Entry points, Shipped docs and Pinning tests, each entry a `path:line` whose line is the import, the guard, the doc line or the test line it stands for, and no file in the unit's Affects listed as a caller of itself. Fails on: a group missing, an entry with no line number or pointing at the wrong line, or an Affects file listed as its own caller Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_blast_radius_note.py::BlastRadiusNoteTests::test_the_note_names_each_kind_as_path_line`
  - AC2: The note holds to 300 tokens and counts what it drops. Given a unit whose reach lists more entries than fit, and a unit with no reach, when `repo_map.py blast --unit <id>` runs on each, then the first note is at most 300 tokens by `lib/resume_brief.estimate_tokens` (1,200 characters), each group keeping its first entries in path order and ending `and N more` with the exact count it left out, and the second prints `none found` under each of the four groups. Fails on: a note over 300 tokens, a dropped entry not counted or miscounted, or an empty group left out Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_blast_radius_note.py::BlastRadiusNoteTests::test_the_note_is_capped_at_300_tokens_and_counts_what_it_drops`
  - AC3: A missing map, an unknown unit or one with no Affects is refused. Given no `sdlc-studio/.local/repo-map.json`, or a unit id the project holds no artefact for, or a unit that declares no Affects, when `repo_map.py blast --unit <id>` runs, then it exits 2 naming the fault and its fix (`repo_map.py build`, the id it could not find, or declaring Affects) and prints no note. Fails on: exit 0, a traceback, or any part of a note printed Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_blast_radius_note.py::BlastRadiusNoteTests::test_a_missing_map_unknown_unit_or_no_affects_is_refused`
- Independent review: qa-seat-US1457-claude (qa) APPROVE (2026-12-16).
- Known issues:
  - unpriced (close gap): US1457: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units US1457 --agent A`.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0733, on 2026-12-16 over fingerprint 5433543f9a26a5bf.
- Report: RPT0065.

### US1458: Builder and reviewer briefs open with the sprint goal and carry the unit's blast-radius note within the brief budget

- What changed: Builder and reviewer briefs open with the sprint goal and carry the unit's blast-radius note within the brief budget (3 points).
- Criteria passed:
  - AC1: Both briefs open with the sprint goal on one line. Given an open run whose run state holds a `sprint_goal`, including one of several lines and one over 200 characters, when `sprint.py lane brief --units <id>` and `critic.py brief --unit <id> --seat qa` run, then the first line of each is `Sprint goal: <the goal>`, its whitespace collapsed to one line and cut at 200 characters ending `...`, and with no goal set the first line is `Sprint goal: none set for this run`. Fails on: the goal on any line but the first, a goal spread over several lines, a goal line over 200 characters, or a brief with no goal line Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_lane_builder_brief.py::BuilderBriefTests::test_both_briefs_open_with_the_sprint_goal`
  - AC2: Both briefs carry the unit's blast-radius note, or name the build. Given a project with a built repo map, when the lane brief and the review brief are printed for a unit, then each carries the unit's note under a `Blast radius` heading, the same text `repo_map.py blast --unit <id>` prints, after the Affects list in the lane brief and after the diff scope in the review brief; with no repo map each carries one line naming `repo_map.py build` in its place and still exits 0. Fails on: a brief without the note, a note differing from the one `blast` prints, or a brief refused for want of a map Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_brief_reach.py::BlastRadiusBriefTests::test_both_briefs_carry_the_note_or_name_the_build`
  - AC3: The goal line and the note fit the brief's byte ceiling. Given a lane brief for a fixture unit with a 200-character goal and a 300-token note, when its UTF-8 size is measured against the same brief with no goal set and no map, then it is at most 1,600 bytes larger and under `lib/lanes.BRIEF_MAX_BYTES` (120,000), the ceiling `lane run` and `drive step` refuse a brief past. Fails on: growth over 1,600 bytes, or a brief at or over `BRIEF_MAX_BYTES` Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_lane_builder_brief.py::BuilderBriefTests::test_the_goal_and_note_fit_the_brief_byte_ceiling`
- Independent review: qa-seat-US1458-claude (qa) APPROVE (2026-12-16).
- Known issues:
  - unpriced (close gap): US1458: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units US1458 --agent A`.
  - BG2070 (Low): US1458 brief tests: 400-char goal-cut mutant survives, the 200-char boundary is unpinned, a truncated blast note passes AC2, and the changelog says 'lane brief' for both - deferred, ruled by Claude for Darren Benson (operator), under D0732 and D0733.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0733, on 2026-12-16 over fingerprint 5433543f9a26a5bf.
- Report: RPT0065.

### US1459: A builder can return QUESTION naming a sibling instance of its defect and a proposed Affects widening

- What changed: A builder can return QUESTION naming a sibling instance of its defect and a proposed Affects widening (2 points).
- Criteria passed:
  - AC1: The builder definition states the QUESTION outcome and when to use it. Given `templates/agents/sdlc-builder.md` and this repository's copy, when read, then its `## Hand-back` names the outcome as DONE, BLOCKED, HANDOFF or QUESTION, and its `## How you work` says that a sibling instance of the unit's own defect class outside its Affects, without which a criterion would be false, stops the build before staging and returns QUESTION with the question file, while a sibling outside the class is listed in the hand-in and the build carries on, and that HANDOFF stays the approach-review and call-budget path; the copy matches the template byte for byte. Fails on: QUESTION missing from the outcomes, either the stop rule or the carry-on rule missing, or the copy differing Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_agent_definitions.py::AgentDefinitionTests::test_the_builder_card_states_the_question_outcome_and_its_bar`
  - AC2: The lane brief names the question file and its two fields. Given a unit in an open run, when `sprint.py lane brief --units <id>` runs, then its obligations carry one QUESTION line naming the file `.sdlc-hand-in/<unit>-question.md` at the worktree's top (`sdlc-studio/.local/lane/<unit>-question.md` for an `Isolation: home` lane), its two fields, `Sibling: <path>:<line> - <why>` and `Widen Affects: <path>, ...`, the rule to stop before staging, and that `sprint lane land` holds the unit until the question is answered. Fails on: no QUESTION line, another file path, a field missing, or an `Isolation: home` lane's brief naming the worktree folder Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_lane_brief_hand_back_checks.py::LaneBriefHandBackChecksTests::test_the_brief_states_the_question_outcome_and_its_file`
  - AC3: The sprint help names QUESTION beside HANDOFF. Given `help/sprint.md`, when the paragraph of its `## Lanes: dispatching work and accepting it back` section that describes `HANDOFF.md` is read, then that paragraph names QUESTION, the question file and that `lane land` holds the unit until the question is answered. Fails on: QUESTION named only outside that section, or the paragraph missing the file or the hold Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_lane_brief_hand_back_checks.py::LaneBriefHandBackChecksTests::test_the_help_names_question_beside_handoff`
- Independent review: qa-seat-US1459-claude (qa) APPROVE (2026-12-16).
- Known issues:
  - unpriced (close gap): US1459: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units US1459 --agent A`.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0733, on 2026-12-16 over fingerprint 5433543f9a26a5bf.
- Report: RPT0065.

### US1460: lane land refuses a unit with an unanswered QUESTION until an Affects widening answers it

- What changed: lane land refuses a unit with an unanswered QUESTION until an Affects widening answers it (3 points).
- Criteria passed:
  - AC1: lane land refuses an unanswered QUESTION and lands nothing. Given a worktree whose `.sdlc-hand-in/<unit>-question.md` proposes `Widen Affects:` paths that the unit's Affects in the root checkout does not hold, with a staged change and with nothing staged, when `sprint.py lane land --worktree <wt> --units <unit>` runs, then it exits 2 naming the unit, each `Sibling:` path:line, the paths to widen and the two ways to answer, and leaves the target branch's tip, the worktree's index and the question file unchanged; with nothing staged the refusal is the question's, not the nothing-staged one. Fails on: exit 0, any commit, a changed index or question file, or the nothing-staged refusal in place of the question's Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_lane_land_question.py::LaneLandQuestionTests::test_an_unanswered_question_refuses_and_lands_nothing`
  - AC2: A widening of Affects answers it, and only a full one. Given the same question, when the unit's `Affects:` field in the root checkout is widened by the ordinary artefact edit to hold every path the question proposes and the builder has staged, then `lane land` lands the unit, prints that the widening answered the question, keeps the question file under the landing's `landed/` folder beside the approach files and clears it from `.sdlc-hand-in/`; a widening holding only some of the paths still refuses, naming the rest. Fails on: a refusal after the full widening, a landing after a partial one, or the question file not kept Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_lane_land_question.py::LaneLandQuestionTests::test_a_full_widening_answers_the_question_and_keeps_the_file`
  - AC3: A filed bug answers it in place of a widening. Given the question file carries `Answered-by: <id>`, when `lane land` runs, then for an id that resolves to a bug the project holds (the sibling filed as its own unit with `file_finding.py`) it lands and names the bug, and for an id the project holds no artefact for, or one that is not a bug, it still refuses, naming the id. Fails on: a landing on an unknown or non-bug id, or a refusal on a held bug Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_lane_land_question.py::LaneLandQuestionTests::test_a_filed_bug_answers_the_question_and_an_unknown_id_does_not`
- Independent review: qa-seat-US1460-claude (qa) APPROVE (2026-12-16).
- Known issues:
  - unpriced (close gap): US1460: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units US1460 --agent A`.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0733, on 2026-12-16 over fingerprint 5433543f9a26a5bf.
- Report: RPT0065.

### US1461: The orchestrator guidance names the run folder, the tools to turn off and the per-run session or compaction rule

- What changed: The orchestrator guidance names the run folder, the tools to turn off and the per-run session or compaction rule (1 point).
- Criteria passed:
  - AC1: The guidance's Run folder row names where to start the orchestrator. Given the `Orchestrator setup` table of reference-sprint.md, when its `Run folder` row is read, then it says to start the orchestrator from the project's own folder rather than a neighbouring one, and why: the project's CLAUDE.md, agent definitions and hooks load from there. Fails on: no table or no such row, or the rule stated only elsewhere in the page Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_orchestrator_guidance.py::OrchestratorGuidanceTests::test_the_run_folder_row`
  - AC2: The Tools to turn off row names the three kinds and why. Given the `Orchestrator setup` table of reference-sprint.md, when its `Tools to turn off` row is read, then it names MCP servers, plugins and skills the run never calls, and says their definitions are paid on every call. Fails on: a kind missing from the row, or no reason given Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_orchestrator_guidance.py::OrchestratorGuidanceTests::test_the_tools_to_turn_off_row`
  - AC3: The Session row gives the per-run rule and the compaction point. Given the `Orchestrator setup` table of reference-sprint.md, when its `Session` row is read, then it says to start a fresh session per run, or else to compact at about 250k tokens of context. Fails on: the row missing either the fresh-session rule or the 250k compaction point Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_orchestrator_guidance.py::OrchestratorGuidanceTests::test_the_session_row`
  - AC4: The doctrine points at the guidance. Given reference-doctrine.md, when its `## Working habits` section is read, then one bullet in it links `reference-sprint.md#orchestrator-setup`. Fails on: no link in that section, or a link only elsewhere in the page Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_orchestrator_guidance.py::OrchestratorGuidanceTests::test_the_doctrine_links_the_guidance`
- Independent review: qa-seat-US1461-claude (qa) APPROVE (2026-12-16).
- Known issues:
  - unpriced (close gap): US1461: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units US1461 --agent A`.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0733, on 2026-12-16 over fingerprint 5433543f9a26a5bf.
- Report: RPT0065.

### US1396: The close and the report lead with price-table dollars per model and component, label the weighted figure as a comparison unit, and put a one-line cost under the verdict

- What changed: The close and the report lead with price-table dollars per model and component, label the weighted figure as a comparison unit, and put a one-line cost under the verdict (5 points).
- Criteria passed:
  - AC1: Given a closed run whose meter carries a per-model split priced by the table, and an earlier signed run, when `sprint_report.py` writes its page, then a one-line Cost line sits directly under the Verdict stating the run's dollars and dollars per point beside the previous signed run's dollars and dollars per point, and in the Estimates table the Dollar cost row comes before the Priced cost row, whose measure and basis call it a fixed-weight comparison unit and no longer the run's headline cost. Fails on: no Cost line under the verdict, the weighted row above the dollars, or the weighted figure called cost or headline anywhere on the page Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_cost_dollars_lead.py::DollarsLeadTests::test_report_puts_a_dollar_cost_line_under_the_verdict_and_labels_the_weighted_row`
  - AC2: Given the page's new cost line and relabelled rows, when the evidence annex and the page's stamp are read, then the annex lists the new figure and rule mark with its minor version raised by one from what it held when the unit started, `EVIDENCE_SCHEMA_VERSION` equals it, and a page signed before the change still re-derives its signed fingerprint. Fails on: a new key the annex lacks, an unchanged version, or a signed page failing to re-derive Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_cost_dollars_lead.py::DollarsLeadTests::test_annex_records_the_dollar_headline_and_old_pages_still_verify`
- Independent review: qa-seat-US1396-claude (qa) APPROVE (2026-12-16).
- Known issues:
  - unpriced (close gap): US1396: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units US1396 --agent A`.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0733, on 2026-12-16 over fingerprint 5433543f9a26a5bf.
- Report: RPT0065.

### US1397: Cost per point in the plan, the report and the retro is dollars per point from the price table, never weighted tokens multiplied by an input price

- What changed: Cost per point in the plan, the report and the retro is dollars per point from the price table, never weighted tokens multiplied by an input price (5 points).
- Criteria passed:
  - AC1: Given three or more earlier signed runs whose pages state Dollars per point, and a run whose gate-cleared units carry Points, when `sprint.py close` runs its cost check, then the `close: cost per point:` line states the run's dollars per gate-cleared point from the price table against the median of those runs' dollars per point, naming them, and the regression issue is raised on that dollar ratio. Fails on: the line stated in priced input-equivalent tokens, or a baseline formed from weighted tokens Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_cost_dollars_per_point.py::DollarsPerPointTests::test_close_cost_check_is_in_dollars_per_point`
  - AC2: Given the same earlier runs, when `sprint.py plan` prints its cost budget, then the budget and its per-point rate are in US dollars from the same baseline the close reads, and with fewer runs than the baseline needs it says UNMEASURED and why. Fails on: the plan and the close reading two different baselines, or the budget in weighted tokens Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_cost_dollars_per_point.py::DollarsPerPointTests::test_plan_cost_budget_is_in_dollars_from_the_close_baseline`
  - AC3: Given a fixture run on claude-opus-5-5 whose tokens are mostly cache reads, and the same fixture on claude-opus-5, when the report and the retro state the run's cost per point, then each states the price table's per-component dollar sum over the delivered points for its own model, ahead of any weighted per-point figure, and no dollar figure on either is the weighted total times an input price. Fails on: the two models reporting the same dollars, or a dollar figure equal to weighted tokens at the input price Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_cost_dollars_per_point.py::DollarsPerPointTests::test_report_and_retro_dollars_per_point_follow_each_models_table_price`
- Independent review: qa-seat-US1397-claude (qa) APPROVE (2026-12-16).
- Known issues:
  - unpriced (close gap): US1397: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units US1397 --agent A`.
  - BG2074 (Low): US1397 leftovers: US1095 AC1/AC2/AC4 still describe tokens, `cost.baseline_per_point` is a dead key, `run_dollars`' delegated branch is untested - deferred, ruled by Claude for Darren Benson (operator), under D0732 and D0733.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0733, on 2026-12-16 over fingerprint 5433543f9a26a5bf.
- Report: RPT0065.

### US1398: `loop_guard`'s spend appetite can be declared in US dollars, and an appetite declared in weighted tokens is still read and named as such

- What changed: `loop_guard`'s spend appetite can be declared in US dollars, and an appetite declared in weighted tokens is still read and named as such (5 points).
- Criteria passed:
  - AC1: Given a run whose dollar spend appetite is declared by `loop_guard.py budget --appetite-spend-usd N`, by `sprint plan --appetite-spend-usd N` stamped on the run, or by config `appetite.spend_usd`, and a meter reading priced from the table, when `loop_guard.py budget` runs, then spend is judged in price-table dollars: it warns at 75 and 95 per cent, exits the budget code at or over the ceiling, and names the figure in US dollars. Fails on: a dollar ceiling compared with weighted tokens, or the flag, stamp or key ignored Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_loop_guard_spend_usd.py::SpendUsdTests::test_a_dollar_appetite_is_judged_in_price_table_dollars`
  - AC2: Given a run whose appetite is declared only in weighted tokens (`--appetite-spend`, the run's `appetite.spend`, or config `appetite.spend` or `capacity.spend`), when budget runs, then it is judged as before and every line that reports it names its unit as weighted input-equivalent tokens, a fixed-weight comparison unit, not dollars. Fails on: a token appetite no longer read, or reported as dollars or as cost Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_loop_guard_spend_usd.py::SpendUsdTests::test_a_token_appetite_is_still_read_and_named_as_weighted_tokens`
  - AC3: Given a dollar appetite and a reading with a model the price table does not price, or a table that cannot be read, when budget runs, then spend is NOT JUDGED at that boundary naming why, never counted as $0, and minutes and units still judge; a negative `appetite.spend_usd` or flag is refused at plan. Fails on: an unpriced model read as $0, or the breaker stopping on an unreadable price Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_loop_guard_spend_usd.py::SpendUsdTests::test_an_unpriced_reading_leaves_a_dollar_appetite_unjudged`
- Independent review: qa-seat-US1398-claude (qa) APPROVE (2026-12-16).
- Known issues:
  - unpriced (close gap): US1398: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units US1398 --agent A`.
  - BG2073 (Low): US1398 dollar ceiling: resize carry-over, spend early return and re-plan raise fallback untested, and the refusal prints unbounded as '$0.00' - deferred, ruled by Claude for Darren Benson (operator), under D0732 and D0733.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0733, on 2026-12-16 over fingerprint 5433543f9a26a5bf.
- Report: RPT0065.

### US1399: The report's trend table marks where a run's cost figure changed basis

- What changed: The report's trend table marks where a run's cost figure changed basis (3 points).
- Criteria passed:
  - AC1: Given earlier signed pages in the Review yield's dollars per point table, some filed under the fixed-weight cost headline and some under the dollar headline US1396 stamps, or under different cost rule marks (`usd_cost`, `lane_run_dollars`, `mixed_harness_dollars`), when the report is written, then each row whose cost rule marks differ from the row above it carries a basis-change mark naming the marks that changed, and a row on the same basis carries none. Fails on: no mark where the basis changed, or a mark on a row whose basis did not Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_report_trend_basis.py::TrendBasisTests::test_a_row_on_a_new_cost_basis_is_marked_and_names_the_change`
  - AC2: Given an earlier page filed before any cost rule mark existed, when the table is written, then its row is marked as on an unrecorded basis rather than assumed to match, and its figure is shown as filed, never re-priced. Fails on: an unstamped page read as the current basis, or its figure re-priced Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_report_trend_basis.py::TrendBasisTests::test_a_page_with_no_cost_rule_mark_is_marked_unrecorded`
  - AC3: Given the new mark cell, when the evidence annex is read against a written page, then the annex lists the row key with what it means, its minor version is raised by one from what it held when the unit started, and `EVIDENCE_SCHEMA_VERSION` equals it. Fails on: a page row key the annex lacks, or an unchanged version Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_report_trend_basis.py::TrendBasisTests::test_annex_lists_the_basis_mark_under_a_raised_version`
- Independent review: qa-seat-US1399-claude (qa) APPROVE (2026-12-16).
- Known issues:
  - unpriced (close gap): US1399: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units US1399 --agent A`.
  - BG2075 (Low): US1399 trend basis: revalidate's `trend_basis_rule` line, `page_cost_marks`' value check and the annex's `yield_basis` row are unpinned or wrong - deferred, ruled by Claude for Darren Benson (operator), under D0732 and D0733.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0733, on 2026-12-16 over fingerprint 5433543f9a26a5bf.
- Report: RPT0065.

### US1251: The evidence pack groups changes by risk class, high-risk first, each with its second seat verdict

- What changed: The evidence pack groups changes by risk class, high-risk first, each with its second seat verdict (5 points).
- Criteria passed:
  - AC1: Given signed reports whose delivered units carry `Risk-class` high, elevated and standard in their committed files, listed in the reports in another order, when `release_cut.py evidence-pack --version X.Y.Z --reports ...` writes the pack, then the changes sit under one heading per class in the order high, elevated, standard, each unit under its own class and once only, and a class with no change has no heading. Fails on: report order kept, a unit listed under two classes, or a high-risk change below a standard one Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_evidence_pack_risk_groups.py::RiskGroupTests::test_changes_are_grouped_by_class_with_high_first`
  - AC2: Given a high-class unit whose committed ledger holds an independent verdict from each of two seats, and a standard unit reviewed by one, when the pack is written, then the high-risk entry names the second seat, its verdict and its date on a line of its own, and the standard entry carries no such line. Fails on: the second seat's verdict folded into the general review line, or the first seat's verdict printed twice Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_evidence_pack_risk_groups.py::RiskGroupTests::test_a_high_risk_change_states_its_second_seat_verdict`
  - AC3: Given a high-class unit whose committed ledger holds one independent seat's verdict, or a second verdict that `critic.independence` does not accept, when the pack is written, then the entry states that no second seat verdict is recorded, and the pack is still written. Fails on: the line left out, so a change board reads a high-risk change as doubly reviewed when it was not Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_evidence_pack_risk_groups.py::RiskGroupTests::test_a_missing_second_seat_verdict_is_stated`
  - AC4: Given a delivered unit whose committed file carries no `Risk-class`, and another whose class is edited in the working tree after the commit, when the pack is written at that commit, then the first is listed under standard and named as carrying no recorded class, and the second is grouped by its committed class. Fails on: an unclassed unit dropped from the pack, or an uncommitted edit moving a change between groups Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_evidence_pack_risk_groups.py::RiskGroupTests::test_an_unknown_class_reads_standard_and_the_commit_decides`
- Independent review: qa-seat-US1251-claude (qa) APPROVE (2026-12-16).
- Known issues:
  - unpriced (close gap): US1251: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units US1251 --agent A`.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0733, on 2026-12-16 over fingerprint 5433543f9a26a5bf.
- Report: RPT0065.

### US1252: The evidence pack is described in the versioned evidence annex, so a consumer reads it without the tool

- What changed: The evidence pack is described in the versioned evidence annex, so a consumer reads it without the tool (3 points).
- Criteria passed:
  - AC1: Given a pack `release_cut.py evidence-pack` writes in a throwaway repository, and the annex's evidence pack heading, when the pack's headings and entry labels are read against the annex tables, then every heading and every entry label the pack carries is a row of the annex, with what it means and where its value is read from, and every row the annex lists as always written is on the pack. Fails on: a label the pack writes and the annex lacks, or an annex row no pack carries Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_evidence_annex_pack.py::PackAnnexTests::test_a_written_pack_conforms_to_the_annex`
  - AC2: Given the same pack, when its head is read, then it states `evidence_schema` in major.minor form, equal to the annex's version, and `release_cut.py`'s staleness check still reads the pack's header. Fails on: a pack carrying no version, one that differs from the annex it was written under, or a fresh pack reported stale Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_evidence_annex_pack.py::PackAnnexTests::test_the_pack_states_the_annex_version`
  - AC3: Given `reference-evidence-schema.md`, when its version line and the evidence pack heading are read, then the annex's minor version is raised by one from what it held when the unit started (1.7 on 2026-12-16), `sprint_report.EVIDENCE_SCHEMA_VERSION` equals it, and the heading says a pack written before the stamp carries none and still reads. Fails on: a new record type added under an unchanged version, or the committed 6.6.3 pack declared invalid Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_evidence_annex_pack.py::PackAnnexTests::test_the_annex_version_is_raised_for_the_pack`
- Independent review: qa-seat-US1252-claude (qa) APPROVE (2026-12-16).
- Known issues:
  - unpriced (close gap): US1252: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units US1252 --agent A`.
  - BG2067 (Low): US1252 annex-conformance test leaves three mutants alive: no-priority issue form, the no-delivery Changes row, conditional rows - deferred, ruled by Claude for Darren Benson (operator), under D0732 and D0733.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0733, on 2026-12-16 over fingerprint 5433543f9a26a5bf.
- Report: RPT0065.

### US1463: A story review routes each non-blocking gap: repaired in-round, recorded once, or filed only as a user-facing defect

- What changed: A story review routes each non-blocking gap: repaired in-round, recorded once, or filed only as a user-facing defect (2 points).
- Criteria passed:
  - AC1: Every story review seat's brief carries the gap route Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_story_gap_route.py::StoryBriefGapRouteTests::test_every_story_seat_brief_carries_the_four_rules_and_a_bug_brief_does_not`
  - AC2: Invariant: `lane accept` never lists a story's owed gaps without their route Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_story_gap_route.py::LaneAcceptGapRouteTests::test_a_story_s_owed_gaps_print_the_route_under_either_hold_setting`
  - AC3: help/sprint.md teaches the same route Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_story_gap_route.py::HelpGapRouteTests::test_help_sprint_states_the_four_rules`
- Independent review: qa-seat-US1463-claude (qa) APPROVE (2026-12-17).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0733, on 2026-12-17 over fingerprint 8745c9bb88f3bc94.
- Report: RPT0066.

### US1464: The run report states the bugs its reviews filed per unit judged and the gaps left recorded

- What changed: The run report states the bugs its reviews filed per unit judged and the gaps left recorded (3 points).
- Criteria passed:
  - AC1: The Review yield section states the bugs the run filed per unit judged Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_sprint_report_review_yield.py::BugsFiledPerUnitTests::test_the_yield_states_bugs_filed_per_judged_unit`
  - AC2: The Review yield section states the gaps left recorded rather than filed Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_sprint_report_review_yield.py::BugsFiledPerUnitTests::test_the_yield_states_the_gaps_recorded`
  - AC3: Invariant: a signed page filed before the figures re-derives as signed Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_sprint_report_review_yield.py::BugsFiledPerUnitTests::test_a_page_signed_before_the_figures_re_derives_as_signed`
- Independent review: qa-seat-US1464-claude (qa) APPROVE (2026-12-17).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0733, on 2026-12-17 over fingerprint 8745c9bb88f3bc94.
- Report: RPT0066.

## Standard-risk changes

### BG1968: BG1962 follow-ups: a `round_refusal` mutant survives, seven triple blank lines were added, and AC18 and Affects name the wrong places

- What changed: BG1962 follow-ups: a `round_refusal` mutant survives, seven triple blank lines were added, and AC18 and Affects name the wrong places (1 point).
- Criteria passed:
  - AC1: Given a unit whose last row is a REJECT and an older standing REJECT from another reviewer, when a third reviewer records the next round, then the refusal names the last rejecter and a fresh admit is read for that row only, and both mutants above fail the test Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_second_seat.py::RoundRefusalNamingTests::test_a_last_round_reject_is_named_over_an_older_standing_one`
- Criteria not ticked: AC2, AC3.
- Risk class: standard (the unit's committed file records no class).
- Independent review: qa-seat-BG1968-claude (qa) APPROVE (2026-12-16).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0733, on 2026-12-16 over fingerprint 38a0f2b268cdf87a.
- Report: RPT0064.

### BG1972: The test-selection head's 40-line boundary is unpinned and three test-selection comments overstate or run long

- What changed: The test-selection head's 40-line boundary is unpinned and three test-selection comments overstate or run long (1 point).
- Criteria passed:
  - AC1: Given test modules with a `reaches` header and a census subject on line 40 and others on line 41, when the suite selector reads them, then the line-40 headers select their modules and the line-41 ones do not, so `_CENSUS_HEAD_LINES` set to 39 or 41 fails Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_gate_selection_reaches_loaders.py::TransitionSelectionTests::test_a_header_on_line_forty_is_read_and_one_on_line_forty_one_is_not`
- Criteria not ticked: AC2.
- Risk class: standard (the unit's committed file records no class).
- Independent review: qa-seat-BG1972-claude (qa) APPROVE (2026-12-16); engineering-seat-BG1972-claude (engineering) APPROVE (2026-12-16).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0733, on 2026-12-16 over fingerprint 38a0f2b268cdf87a.
- Report: RPT0064.

### BG1974: lessons close takes its Status marker from a line inside a raw HTML block, and skips a four-space-indented <!-- as a comment

- What changed: lessons close takes its Status marker from a line inside a raw HTML block, and skips a four-space-indented <!-- as a comment (2 points).
- Criteria passed:
  - AC1: Given a star-list entry whose body holds `<details>`, `<pre>` or `<div>` with a dash line inside, when `lessons revalidate --close` closes it, then the Status bullet takes the star marker and the log passes markdownlint Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_lessons_close_ordered_item.py::RawHtmlBodyMarkerTests::test_a_line_in_a_raw_html_block_does_not_set_the_marker`
  - AC2: Given an entry with a four-space-indented `<!--` line followed by a real list item, when it is closed, then the indented line is not read as a comment and the bullet matches and follows that item as markdownlint requires Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_lessons_close_ordered_item.py::FencedBodyMarkerTests::test_an_indented_comment_opener_is_code_not_a_comment`
- Criteria not ticked: AC3.
- Risk class: standard (the unit's committed file records no class).
- Independent review: qa-seat-BG1974-claude (qa) APPROVE (2026-12-16).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0733, on 2026-12-16 over fingerprint 38a0f2b268cdf87a.
- Report: RPT0064.

### BG1975: The lessons fence opener's no-backtick info string is unpinned, so widening it to any text survives

- What changed: The lessons fence opener's no-backtick info string is unpinned, so widening it to any text survives (1 point).
- Criteria passed:
  - AC1: Given a lesson body whose line of three backticks carries a backtick in its info string and a bare placeholder below it, when `lessons add` and the placeholder lint read it, then no fence is opened, the add is refused naming the bare placeholder, and widening `_FENCE_OPEN_RE`'s info group to `(.*)` fails the test Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_lessons_placeholders.py::RefusalNamesPlaceholderTests::test_a_backtick_in_the_info_string_opens_no_fence`
- Risk class: standard (the unit's committed file records no class).
- Independent review: qa-seat-BG1975-claude (qa) APPROVE (2026-12-16).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0733, on 2026-12-16 over fingerprint 38a0f2b268cdf87a.
- Report: RPT0064.

### BG1976: A status alias that matches another recognised column name fills that column with the wrong value and drops the status

- What changed: A status alias that matches another recognised column name fills that column with the wrong value and drops the status (2 points).
- Criteria passed:
  - AC1: Given an index header `ID | Title | Name` and the status alias `name`, when a row is built or the project's conventions are loaded, then either the Name cell holds the status and the Title cell the title, or the alias is refused with a message naming the clash; the status is never silently dropped Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_sdlc_md.py::StatusAliasRowTests::test_an_alias_naming_a_title_column_keeps_the_status`
  - AC2: Given a status alias equal to `date`, `priority`, `type` or `severity`, when a row is built by each create and reconcile path, then the rule from AC1 applies identically, and a mutant passing `status_aliases=()` at reconcile.py ~935 or artifact.py ~1160 fails a test Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_sdlc_md.py::StatusAliasRowTests::test_an_alias_naming_another_recognised_column_is_handled_by_one_rule`
- Risk class: standard (the unit's committed file records no class).
- Independent review: qa-seat-BG1976-claude (qa) APPROVE (2026-12-16).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0733, on 2026-12-16 over fingerprint 38a0f2b268cdf87a.
- Report: RPT0064.

### BG1977: Paperwork left stale by the sweep: PRD annex row, EP0387 link title, BG0646 AC1 wording, BG1930 AC2 stamp, and two unpinned annex and changelog paths

- What changed: Paperwork left stale by the sweep: PRD annex row, EP0387 link title, BG0646 AC1 wording, BG1930 AC2 stamp, and two unpinned annex and changelog paths (2 points).
- Criteria passed:
  - AC1: ~~Given the PRD, when its Revision History is read, then a row records the evidence annex at version 1.5~~ Struck (BG1992) as already met: the annex 1.5 row predates the bug (0a06f8399, before 5083d3333 filed it) Verify: `manual read sdlc-studio/prd.md: a Revision History row records the annex at version 1.5`
  - AC5: Given reference-evidence-schema.md, when the `mixed_harness_dollars` row's meaning sentence is changed, then a test fails Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_sprint_report.py::MixedHarnessDollarMarkTests::test_the_annex_states_what_mixed_harness_dollars_means`
  - AC6: Given the BG1887 fragment absent and a CHANGELOG line ending `(BG1887).`, when the fragment test runs, then it reads the CHANGELOG line and passes, and fails if that line no longer states what the callers do Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_sprint_report.py::BuildCallersChecklistFallbackTests::test_the_bg1887_entry_is_read_from_the_changelog_once_folded`
- Criteria not ticked: AC2, AC3, AC4.
- Risk class: standard (the unit's committed file records no class).
- Independent review: qa-seat-BG1977-claude (qa) APPROVE (2026-12-16).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0733, on 2026-12-16 over fingerprint 38a0f2b268cdf87a.
- Report: RPT0064.

### BG1978: Two transition tests are looser than the behaviour they guard: the sealed-run reopen check and the Ready-to-Done downgraded-miss claim

- What changed: Two transition tests are looser than the behaviour they guard: the sealed-run reopen check and the Ready-to-Done downgraded-miss claim (1 point).
- Criteria passed:
  - AC1: Given a sealed run reopened with `sprint.py reopen`, when the requirements for a batch story's next move are read, then the test asserts the exact remaining set, so a seal refusal reworded without the run id or SEALED still fails it Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_sprint.py::TheSealIsATransactionTests::test_reopen_is_recorded_and_keeps_the_signature_it_breaks`
  - AC2: Given a Ready story missing only a downgraded Definition of Ready item, when it moves to Done, then nothing is reported, and a mutant that reports the downgraded miss alone fails the test Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_transition.py::UngatedReadyTests::test_a_downgraded_miss_alone_is_not_reported_at_done`
- Criteria not ticked: AC3.
- Risk class: standard (the unit's committed file records no class).
- Independent review: qa-seat-BG1978-claude (qa) APPROVE (2026-12-16).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0733, on 2026-12-16 over fingerprint 38a0f2b268cdf87a.
- Report: RPT0064.

### BG1980: critic.py record and self-check record accept the git user as a unit's Author, so a unit built outside a lane is attributed to the operator and the refusal only surfaces at sign or evidence-pack time

- What changed: critic.py record and self-check record accept the git user as a unit's Author, so a unit built outside a lane is attributed to the operator and the refusal only surfaces at sign or evidence-pack time (1 point).
- Criteria passed: none ticked.
- Criteria not ticked: AC1, AC2.
- Risk class: standard (the unit's committed file records no class).
- Independent review: qa-seat-BG1980-claude (qa) APPROVE (2026-12-16).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0733, on 2026-12-16 over fingerprint 38a0f2b268cdf87a.
- Report: RPT0064.

### BG1982: The PRD has no requirement for the Definition of Ready at transition, the forced Done reopen or the spend-correction ledger, and its transcripts default is stale

- What changed: The PRD has no requirement for the Definition of Ready at transition, the forced Done reopen or the spend-correction ledger, and its transcripts default is stale (1 point).
- Criteria passed: none ticked.
- Criteria not ticked: AC1, AC2, AC3.
- Risk class: standard (the unit's committed file records no class).
- Independent review: qa-seat-BG1982-claude (qa) APPROVE (2026-12-16).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0733, on 2026-12-16 over fingerprint 38a0f2b268cdf87a.
- Report: RPT0064.

### BG1983: Four CHANGELOG 6.6.2 entries name no unit id, so two of them cannot be traced to a bug

- What changed: Four CHANGELOG 6.6.2 entries name no unit id, so two of them cannot be traced to a bug (1 point).
- Criteria passed: none ticked.
- Criteria not ticked: AC1.
- Risk class: standard (the unit's committed file records no class).
- Independent review: qa-seat-BG1983-claude (qa) APPROVE (2026-12-16).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0733, on 2026-12-16 over fingerprint 38a0f2b268cdf87a.
- Report: RPT0064.

### BG1984: The 6.6.2 notes and CHANGELOG say the meter finds the live transcript wherever the harness filed it, which is broader than the search

- What changed: The 6.6.2 notes and CHANGELOG say the meter finds the live transcript wherever the harness filed it, which is broader than the search (1 point).
- Criteria passed: none ticked.
- Criteria not ticked: AC1.
- Risk class: standard (the unit's committed file records no class).
- Independent review: qa-seat-BG1984-claude (qa) APPROVE (2026-12-16).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0733, on 2026-12-16 over fingerprint 38a0f2b268cdf87a.
- Report: RPT0064.

### BG1985: The TRD's ADR-016, cost model and 6.6.2 revision row predate the delta's two-seat repair, lane-run totals and new ledger

- What changed: The TRD's ADR-016, cost model and 6.6.2 revision row predate the delta's two-seat repair, lane-run totals and new ledger (1 point).
- Criteria passed: none ticked.
- Criteria not ticked: AC1, AC2, AC3.
- Risk class: standard (the unit's committed file records no class).
- Independent review: qa-seat-BG1985-claude (qa) APPROVE (2026-12-16).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0733, on 2026-12-16 over fingerprint 38a0f2b268cdf87a.
- Report: RPT0064.

### BG1986: The v6.6.1 and v6.6.2 cut modules hard-code the 6.7 Coverage tail and will fail at the 6.7.0 cut

- What changed: The v6.6.1 and v6.6.2 cut modules hard-code the 6.7 Coverage tail and will fail at the 6.7.0 cut (1 point).
- Criteria passed:
  - AC1: Given specs whose Coverage reads a later release and next minor, when the v661 and v662 cut modules' AC3 tests run, then they pass Verify: `pytest tools/tests/test_lean_release_cut_v662.py::ReleaseCutTests::test_the_specs_read_662`
- Risk class: standard (the unit's committed file records no class).
- Independent review: qa-seat-BG1986-claude (qa) APPROVE (2026-12-16).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0733, on 2026-12-16 over fingerprint 38a0f2b268cdf87a.
- Report: RPT0064.

### BG1987: Three test modules are never selected by a change to their subject and one is credited to the wrong script

- What changed: Three test modules are never selected by a change to their subject and one is credited to the wrong script (1 point).
- Criteria passed: none ticked.
- Criteria not ticked: AC1, AC2, AC3.
- Risk class: standard (the unit's committed file records no class).
- Independent review: qa-seat-BG1987-claude (qa) APPROVE (2026-12-16).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0733, on 2026-12-16 over fingerprint 38a0f2b268cdf87a.
- Report: RPT0064.

### BG1988: Four 6.6.2 commits changed TSD prose with no revision row

- What changed: Four 6.6.2 commits changed TSD prose with no revision row (1 point).
- Criteria passed: none ticked.
- Criteria not ticked: AC1.
- Risk class: standard (the unit's committed file records no class).
- Independent review: qa-seat-BG1988-claude (qa) APPROVE (2026-12-16).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0733, on 2026-12-16 over fingerprint 38a0f2b268cdf87a.
- Report: RPT0064.

### BG1990: A `test_gate` comment says an item comment ended by a blank line is CommonMark, where only markdown-it reads it so

- What changed: A `test_gate` comment says an item comment ended by a blank line is CommonMark, where only markdown-it reads it so (1 point).
- Criteria passed: none ticked.
- Criteria not ticked: AC1.
- Risk class: standard (the unit's committed file records no class).
- Independent review: qa-seat-BG1990-claude (qa) APPROVE (2026-12-16).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0733, on 2026-12-16 over fingerprint 38a0f2b268cdf87a.
- Report: RPT0064.

### BG1991: `review_prep` counts a persona unused when its display name wraps across a line or holds doubled spaces

- What changed: `review_prep` counts a persona unused when its display name wraps across a line or holds doubled spaces (1 point).
- Criteria passed:
  - AC1: Given a PRD that names a persona with its display name wrapped across a line break or with doubled spaces, when `persona_usage` reads it, then the persona counts as referenced Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_review_prep_persona_usage.py::PersonaUsageTests::test_a_wrapped_display_name_counts`
- Risk class: standard (the unit's committed file records no class).
- Independent review: qa-seat-BG1991-claude (qa) APPROVE (2026-12-16).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0733, on 2026-12-16 over fingerprint 38a0f2b268cdf87a.
- Report: RPT0064.

### BG1992: US1362 and US1438 still cast Abena Osei in roles her card does not give her, and BG1977 item 1 is already met

- What changed: US1362 and US1438 still cast Abena Osei in roles her card does not give her, and BG1977 item 1 is already met (1 point).
- Criteria passed: none ticked.
- Criteria not ticked: AC1, AC2, AC3.
- Risk class: standard (the unit's committed file records no class).
- Independent review: qa-seat-BG1992-claude (qa) APPROVE (2026-12-16).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0733, on 2026-12-16 over fingerprint 38a0f2b268cdf87a.
- Report: RPT0064.

### BG1994: An eval fixture still teaches the bug command without summary, steps or fix, and the doc test that pins them scans only top-level docs

- What changed: An eval fixture still teaches the bug command without summary, steps or fix, and the doc test that pins them scans only top-level docs (1 point).
- Criteria passed:
  - AC1: Given evals/scenarios/09-lean-sprint.json, when its bug command examples are read, then each passes --summary, --steps and --fix Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_artifact.py::BugBodyFieldsTests::test_every_shipped_bug_example_passes_summary_steps_and_fix`
  - AC2: Given a bug example without --summary under a nested skill folder or an eval scenario, when the doc test runs, then it fails naming the file Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_artifact.py::BugBodyFieldsTests::test_the_scan_reaches_nested_docs_and_eval_scenarios`
- Risk class: standard (the unit's committed file records no class).
- Independent review: qa-seat-BG1994-claude (qa) APPROVE (2026-12-16).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0733, on 2026-12-16 over fingerprint 38a0f2b268cdf87a.
- Report: RPT0064.

### BG1995: A second --force override leaves the first message's tail in the Forced-override field

- What changed: A second --force override leaves the first message's tail in the Forced-override field (1 point).
- Criteria passed:
  - AC1: Given a story overridden with --force twice, when its Forced-override field is read, then it holds the second override's message alone Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_transition_reopen.py::ForcedOverrideTests::test_a_second_override_replaces_the_whole_field`
- Risk class: standard (the unit's committed file records no class).
- Independent review: qa-seat-BG1995-claude (qa) APPROVE (2026-12-16).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0733, on 2026-12-16 over fingerprint 38a0f2b268cdf87a.
- Report: RPT0064.

### BG1996: US1439 AC1 checks six of the 138 folded fragments

- What changed: US1439 AC1 checks six of the 138 folded fragments (1 point).
- Criteria passed:
  - AC1: Given CHANGELOG.md with any one folded 6.6.2 fragment's text removed, when AC1's test runs, then it fails naming the fragment Verify: `pytest tools/tests/test_lean_release_cut_v662.py::ReleaseCutTests::test_every_folded_fragment_sits_in_the_662_range`
- Risk class: standard (the unit's committed file records no class).
- Independent review: qa-seat-BG1996-claude (qa) APPROVE (2026-12-16).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0733, on 2026-12-16 over fingerprint 38a0f2b268cdf87a.
- Report: RPT0064.

### BG1997: US1427 AC5's stamps-staged clause is pinned by no Verify

- What changed: US1427 AC5's stamps-staged clause is pinned by no Verify (1 point).
- Criteria passed: none ticked.
- Criteria not ticked: AC1.
- Risk class: standard (the unit's committed file records no class).
- Independent review: qa-seat-BG1997-claude (qa) APPROVE (2026-12-16).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0733, on 2026-12-16 over fingerprint 38a0f2b268cdf87a.
- Report: RPT0064.

### BG1999: The TRD's .local state table omits four files shipped code writes, and no test checks writer to row

- What changed: The TRD's .local state table omits four files shipped code writes, and no test checks writer to row (2 points).
- Criteria passed:
  - AC2: Given a .local path a shipped script writes with no table row, when the residue test runs, then it fails naming the path Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_lean_v61_review_residue.py::LocalStateTableTests::test_every_local_writer_has_a_table_row`
- Criteria not ticked: AC1.
- Risk class: standard (the unit's committed file records no class).
- Independent review: qa-seat-BG1999-claude (qa) APPROVE (2026-12-16).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0733, on 2026-12-16 over fingerprint 38a0f2b268cdf87a.
- Report: RPT0064.

### BG2001: The Ctrl-C lane-land test's timer.stop() call site is unpinned

- What changed: The Ctrl-C lane-land test's timer.stop() call site is unpinned (1 point).
- Criteria passed:
  - AC1: Given the Ctrl-C test with its `timer.stop()` replaced by a bounded thread join, when the module runs, then a test fails naming the call site Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_lane_land_commit_timeout_group.py::CtrlCTimerTests::test_the_ctrl_c_test_stops_its_timer`
- Risk class: standard (the unit's committed file records no class).
- Independent review: qa-seat-BG2001-claude (qa) APPROVE (2026-12-16).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0733, on 2026-12-16 over fingerprint 38a0f2b268cdf87a.
- Report: RPT0064.

### BG2004: artifact batch derives a bug's origin without the warning the other filers print

- What changed: artifact batch derives a bug's origin without the warning the other filers print (1 point).
- Criteria passed:
  - AC1: Every command that writes a bug with a derived origin warns on stderr once the bug is written Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_artifact.py::test_batch_warns_on_a_derived_bug_origin`
  - AC2: The behaviour described is corrected: artifact.py batch --type bug writes a derived origin for an item that names none but prints no warning, while `file_finding` and artifact new do, and the... Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_artifact.py::test_batch_warns_on_a_derived_bug_origin`
  - AC3: Following the recorded steps no longer reproduces the defect: Run artifact.py batch --type bug with an item that has no origin and read stderr Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_artifact.py::test_batch_warns_on_a_derived_bug_origin`
  - AC4: The proposed fix lands, pinned by a test: Print the derived-origin warning per item in `cmd_batch`, as it does for a derived reach Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_artifact.py::test_batch_warns_on_a_derived_bug_origin`
- Risk class: standard (the unit's committed file records no class).
- Independent review: qa-seat-BG2004-claude (qa) APPROVE (2026-12-16).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0733, on 2026-12-16 over fingerprint 38a0f2b268cdf87a.
- Report: RPT0064.

### BG2005: The origin tests carry a stale docstring, an unpinned tag derivation and a dead strict branch

- What changed: The origin tests carry a stale docstring, an unpinned tag derivation and a dead strict branch (1 point).
- Criteria passed:
  - AC1: Every origin-derivation path is pinned by a test and every docstring states the derive-and-warn rule Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_finding_origin.py::test_origin_is_derived_from_a_critic_tag_in_the_title`
  - AC2: The behaviour described is corrected: `test_finding_origin.py`'s module docstring says the filing command refuses a bug with no origin, which D0726 reversed\; deriving the origin from a critic tag... Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_finding_origin.py::test_origin_is_derived_from_a_critic_tag_in_the_title`
  - AC3: Following the recorded steps no longer reproduces the defect: Mutate derived = None at `file_finding.py`:1178 and run `test_finding_origin.py`: it stays green Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_finding_origin.py::test_origin_is_derived_from_a_critic_tag_in_the_title`
  - AC4: The proposed fix lands, pinned by a test: Pin the tag derivation, drop or use the strict branch, correct the docstring Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_finding_origin.py::test_origin_is_derived_from_a_critic_tag_in_the_title`
- Risk class: standard (the unit's committed file records no class).
- Independent review: qa-seat-BG2005-claude (qa) APPROVE (2026-12-16).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0733, on 2026-12-16 over fingerprint 38a0f2b268cdf87a.
- Report: RPT0064.

### BG2006: lane land cannot see another clone's gate-host run and its 1800s commit cap has no override

- What changed: lane land cannot see another clone's gate-host run and its 1800s commit cap has no override (2 points).
- Criteria passed:
  - AC1: A land whose gate host is held by any clone waits for it, or is told before its hooks start, instead of being stopped after 1800s Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_lane_land.py::test_land_waits_or_warns_when_another_clone_holds_the_gate_host`
  - AC2: The behaviour described is corrected: On a second machine, lane land's commit hooks fall back to a local run when another clone holds the gate host's lock, and a commit touching critic.py or... Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_lane_land.py::test_land_waits_or_warns_when_another_clone_holds_the_gate_host`
  - AC3: Following the recorded steps no longer reproduces the defect: From a second clone, land a unit touching critic.py while another clone's push gate holds the gate host Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_lane_land.py::test_land_waits_or_warns_when_another_clone_holds_the_gate_host`
  - AC4: The proposed fix lands, pinned by a test: Have the land check the host's lock itself before the commit, or let the commit cap be configured Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_lane_land.py::test_land_waits_or_warns_when_another_clone_holds_the_gate_host`
- Risk class: standard (the unit's committed file records no class).
- Independent review: qa-seat-BG2006-claude (qa) APPROVE (2026-12-16).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0733, on 2026-12-16 over fingerprint 38a0f2b268cdf87a.
- Report: RPT0064.

### BG2007: The shipped-examples test costs about 53 seconds on every commit that selects it

- What changed: The shipped-examples test costs about 53 seconds on every commit that selects it (1 point).
- Criteria passed:
  - AC1: The examples check runs at the push boundary or within the per-commit budget Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_command_examples.py::test_whole_tree_example_run_is_kept_off_the_commit_gate`
  - AC2: The behaviour described is corrected: `test_command_examples.py` runs all 107 examples on each commit that selects it, adding about 53s to the commit gate. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_command_examples.py::test_whole_tree_example_run_is_kept_off_the_commit_gate`
  - AC3: Following the recorded steps no longer reproduces the defect: Commit a change that selects `test_command_examples.py` and time the hook Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_command_examples.py::test_whole_tree_example_run_is_kept_off_the_commit_gate`
  - AC4: The proposed fix lands, pinned by a test: Mark the whole-tree example run for the push boundary and keep a cheap per-commit check Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_command_examples.py::test_whole_tree_example_run_is_kept_off_the_commit_gate`
- Risk class: standard (the unit's committed file records no class).
- Independent review: qa-seat-BG2007-claude (qa) APPROVE (2026-12-16).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0733, on 2026-12-16 over fingerprint 38a0f2b268cdf87a.
- Report: RPT0064.

### BG2008: A Reach heading inside a code fence still counts as the bug's Reach

- What changed: A Reach heading inside a code fence still counts as the bug's Reach (1 point).
- Criteria passed:
  - AC1: A heading inside a code fence never opens or closes a bug section Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_validate_bug_reach.py::test_a_reach_heading_inside_a_code_fence_is_not_a_section`
  - AC2: The behaviour described is corrected: validate's `bug_reach_gaps` reads a '## Reach' line inside a fenced code block as the section heading. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_validate_bug_reach.py::test_a_reach_heading_inside_a_code_fence_is_not_a_section`
  - AC3: Following the recorded steps no longer reproduces the defect: Put a fenced block holding '## Reach' and a bullet in a bug with no real Reach, then run validate Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_validate_bug_reach.py::test_a_reach_heading_inside_a_code_fence_is_not_a_section`
  - AC4: The proposed fix lands, pinned by a test: Skip fenced lines when finding section headings Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_validate_bug_reach.py::test_a_reach_heading_inside_a_code_fence_is_not_a_section`
- Risk class: standard (the unit's committed file records no class).
- Independent review: qa-seat-BG2008-claude (qa) APPROVE (2026-12-16).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0733, on 2026-12-16 over fingerprint 38a0f2b268cdf87a.
- Report: RPT0064.

### BG2009: The lane criteria parser refuses a story heading of the form AC1 (invariant)

- What changed: The lane criteria parser refuses a story heading of the form AC1 (invariant) (1 point).
- Criteria passed:
  - AC1: Every criterion heading the story template allows is parsed as a criterion Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_lane_brief_hand_back_checks.py::test_a_labelled_criterion_heading_is_parsed`
  - AC2: The behaviour described is corrected: sprint.py lane brief reads only '### ACn: Title', so a story criterion headed '### AC1 (invariant): ...' is not parsed as a criterion and has to be written as... Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_lane_brief_hand_back_checks.py::test_a_labelled_criterion_heading_is_parsed`
  - AC3: Following the recorded steps no longer reproduces the defect: Head a story criterion '### AC1 (invariant): x' and run sprint.py lane brief Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_lane_brief_hand_back_checks.py::test_a_labelled_criterion_heading_is_parsed`
  - AC4: The proposed fix lands, pinned by a test: Accept a parenthesised label between the number and the colon Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_lane_brief_hand_back_checks.py::test_a_labelled_criterion_heading_is_parsed`
- Risk class: standard (the unit's committed file records no class).
- Independent review: qa-seat-BG2009-claude (qa) APPROVE (2026-12-16).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0733, on 2026-12-16 over fingerprint 38a0f2b268cdf87a.
- Report: RPT0064.

### BG2011: Reach and invariant filing has six unpinned or overstated edges

- What changed: Reach and invariant filing has six unpinned or overstated edges (2 points).
- Criteria passed:
  - AC1: Every reach and invariant writer refuses or derives consistently, and each behaviour is pinned by a test Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_bug_reach.py::test_reach_and_invariant_writers_are_pinned`
  - AC2: The behaviour described is corrected: The full-tier review of US1446 found six gaps: Reach prose-safing in `reach_section` is unpinned (a forged metadata line passes the tests)\; triage's... Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_bug_reach.py::test_reach_and_invariant_writers_are_pinned`
  - AC3: Following the recorded steps no longer reproduces the defect: Run the surviving mutants listed in the US1446 full-tier verdict against `test_bug_reach.py` Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_bug_reach.py::test_reach_and_invariant_writers_are_pinned`
  - AC4: The proposed fix lands, pinned by a test: Pin each behaviour with a test, align artifact.py new with `file_finding` on an empty invariant, test triage's rule with `real_text` Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_bug_reach.py::test_reach_and_invariant_writers_are_pinned`
- Risk class: standard (the unit's committed file records no class).
- Independent review: qa-seat-BG2011-claude (qa) APPROVE (2026-12-16).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0733, on 2026-12-16 over fingerprint 38a0f2b268cdf87a.
- Report: RPT0064.

### BG2022: The signed run report and its evidence annex carry no count of filed bugs by origin

- What changed: The signed run report and its evidence annex carry no count of filed bugs by origin (2 points).
- Criteria passed:
  - AC1: Every report of record that counts a run's filed bugs counts them by origin as the operator summary does Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_sprint_report.py::test_signed_report_counts_filed_bugs_by_origin`
  - AC2: A signed report page and its annex carry the filed bugs' origin counts, unrecorded included Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_sprint_report.py::test_signed_report_counts_filed_bugs_by_origin`
- Risk class: standard (the unit's committed file records no class).
- Independent review: qa-seat-BG2022-claude (qa) APPROVE (2026-12-16).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0733, on 2026-12-16 over fingerprint 38a0f2b268cdf87a.
- Report: RPT0064.

### BG2023: The signed report shows a unit passed on an all-pre-existing REJECT as delivered with no note

- What changed: The signed report shows a unit passed on an all-pre-existing REJECT as delivered with no note (2 points).
- Criteria passed:
  - AC1: Every unit a run moved on a REJECT verdict is named as such in the signed report Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_sprint_report.py::test_report_names_a_unit_passed_on_a_pre_existing_reject`
  - AC2: A report for a run with a unit accepted on an all-pre-existing REJECT names that unit and the REJECT Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_sprint_report.py::test_report_names_a_unit_passed_on_a_pre_existing_reject`
- Risk class: standard (the unit's committed file records no class).
- Independent review: qa-seat-BG2023-claude (qa) APPROVE (2026-12-16).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0733, on 2026-12-16 over fingerprint 38a0f2b268cdf87a.
- Report: RPT0064.

### BG2024: sprint batch add records no reason, so the signed report reads added - no reason recorded

- What changed: sprint batch add records no reason, so the signed report reads added - no reason recorded (1 point).
- Criteria passed:
  - AC1: Every unit added to an open run's batch is recorded with the reason it was added Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_batch_add_affects_wording.py::test_batch_add_without_reason_is_refused`
  - AC2: sprint batch add without --reason is refused and nothing is added Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_batch_add_affects_wording.py::test_batch_add_without_reason_is_refused`
- Risk class: standard (the unit's committed file records no class).
- Independent review: qa-seat-BG2024-claude (qa) APPROVE (2026-12-16).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0733, on 2026-12-16 over fingerprint 38a0f2b268cdf87a.
- Report: RPT0064.

### BG2025: The shipped-examples extractor never runs a console fence and has unpinned prefix branches and an undocumented placeholder

- What changed: The shipped-examples extractor never runs a console fence and has unpinned prefix branches and an undocumented placeholder (2 points).
- Criteria passed:
  - AC1: Every fence language and script prefix `command_audit.py` examples declares is extracted, run and pinned by a test Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_command_examples.py::test_a_console_fence_example_is_extracted .claude/skills/sdlc-studio/scripts/tests/test_command_examples.py::test_each_skill_prefix_branch_is_pinned`
  - AC2: A console fence with a $-prompted skill command is extracted and run Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_command_examples.py::test_a_console_fence_example_is_extracted`
  - AC3: Each `_SKILL_PREFIX_RE` branch is pinned so that removing it fails a test Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_command_examples.py::test_each_skill_prefix_branch_is_pinned`
- Risk class: standard (the unit's committed file records no class).
- Independent review: qa-seat-BG2025-claude (qa) APPROVE (2026-12-16).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0733, on 2026-12-16 over fingerprint 38a0f2b268cdf87a.
- Report: RPT0064.

### BG2026: The PRD PATH row's usage clause is unpinned and understates where the stub directory applies

- What changed: The PRD PATH row's usage clause is unpinned and understates where the stub directory applies (1 point).
- Criteria passed:
  - AC1: The PATH row states exactly where `command_audit.py` examples puts its stub directory, and a test holds that statement Verify: `pytest tools/tests/test_lean_prd_refresh.py::test_path_row_states_where_the_stubs_apply`
  - AC3: Emptying the PATH row's usage clause fails a test Verify: `pytest tools/tests/test_lean_prd_refresh.py::test_path_row_states_where_the_stubs_apply`
- Criteria not ticked: AC2.
- Risk class: standard (the unit's committed file records no class).
- Independent review: qa-seat-BG2026-claude (qa) APPROVE (2026-12-16).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0733, on 2026-12-16 over fingerprint 38a0f2b268cdf87a.
- Report: RPT0064.

### BG2027: refine writes a persona's name as the As-line and a fixed So-that that names no persona goal

- What changed: refine writes a persona's name as the As-line and a fixed So-that that names no persona goal (1 point).
- Criteria passed:
  - AC1: Every story refine writes names its persona's role and the End goal it serves Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_refine.py::test_story_names_persona_role_and_end_goal`
  - AC2: A story refine writes names the persona's role and an End goal in its So-that Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_refine.py::test_story_names_persona_role_and_end_goal`
- Risk class: standard (the unit's committed file records no class).
- Independent review: qa-seat-BG2027-claude (qa) APPROVE (2026-12-16).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0733, on 2026-12-16 over fingerprint 38a0f2b268cdf87a.
- Report: RPT0064.

### BG2028: Reach, invariant and origin flags are accepted on a CR and silently dropped

- What changed: Reach, invariant and origin flags are accepted on a CR and silently dropped (1 point).
- Criteria passed:
  - AC1: Every creator either writes a field it is given or refuses it; none drops a bug-only field silently Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_bug_reach.py::test_bug_only_fields_are_refused_on_other_types`
  - AC2: `file_finding.py` file and artifact.py new refuse --reach, --invariant, --origin and --origin-source on a non-bug type and write nothing Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_bug_reach.py::test_bug_only_fields_are_refused_on_other_types`
- Risk class: standard (the unit's committed file records no class).
- Independent review: qa-seat-BG2028-claude (qa) APPROVE (2026-12-16).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0733, on 2026-12-16 over fingerprint 38a0f2b268cdf87a.
- Report: RPT0064.

### BG2029: A multi-line reach list item lands raw in the body and can forge a heading

- What changed: A multi-line reach list item lands raw in the body and can forge a heading (1 point).
- Criteria passed:
  - AC1: Every reach value, from a flag, a string or a list item, lands only as bullets inside the Reach section Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_bug_reach.py::test_a_multi_line_reach_item_forges_no_heading`
  - AC2: A list-item reach holding newlines and a heading line is split or refused, and no heading is written outside a bullet Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_bug_reach.py::test_a_multi_line_reach_item_forges_no_heading`
- Risk class: standard (the unit's committed file records no class).
- Independent review: qa-seat-BG2029-claude (qa) APPROVE (2026-12-16).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0733, on 2026-12-16 over fingerprint 38a0f2b268cdf87a.
- Report: RPT0064.

### BG2030: breakdown and goal-review brief re-derive a worklist without --include-low, and the brief tracebacks on an all-Low report

- What changed: breakdown and goal-review brief re-derive a worklist without --include-low, and the brief tracebacks on an all-Low report (2 points).
- Criteria passed:
  - AC1: Every command that reads a report's worklist derives the same batch the plan took, and refuses rather than tracebacks Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_close_stop_rule.py::test_worklist_readers_take_low_items_with_the_plan .claude/skills/sdlc-studio/scripts/tests/test_close_stop_rule.py::test_goal_review_brief_refuses_an_all_low_report`
  - AC2: breakdown and goal-review brief take the Low items when the plan took them Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_close_stop_rule.py::test_worklist_readers_take_low_items_with_the_plan`
  - AC3: goal-review brief on an all-Low report prints a refusal and exits non-zero with no traceback Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_close_stop_rule.py::test_goal_review_brief_refuses_an_all_low_report`
- Risk class: standard (the unit's committed file records no class).
- Independent review: qa-seat-BG2030-claude (qa) APPROVE (2026-12-16).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0733, on 2026-12-16 over fingerprint 38a0f2b268cdf87a.
- Report: RPT0064.

### BG2033: The test-noise budget has one line of margin and no zero entries for CR0787's new modules

- What changed: The test-noise budget has one line of margin and no zero entries for CR0787's new modules (1 point).
- Criteria passed:
  - AC1: Every test module the full run collects has its own noise budget entry Verify: `pytest tools/tests/test_test_noise.py::test_every_collected_module_has_a_noise_budget_entry`
- Criteria not ticked: AC2.
- Risk class: standard (the unit's committed file records no class).
- Independent review: qa-seat-BG2033-claude (qa) APPROVE (2026-12-16).
- Known issues:
  - unpriced (close gap): BG2033: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG2033 --agent A`.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0733, on 2026-12-16 over fingerprint 38a0f2b268cdf87a.
- Report: RPT0064.

### BG2039: BG2026 re-created changelog.d/BG2002.md after v6.6.3 consumed it, so the release-notes test reports a pending fragment

- What changed: BG2026 re-created changelog.d/BG2002.md after v6.6.3 consumed it, so the release-notes test reports a pending fragment (1 point).
- Criteria passed:
  - AC1: No commit re-creates a changelog fragment for a unit an earlier release already consumed Verify: `pytest tools/tests/test_lean_release_notes.py`
  - AC2: The release-notes test passes on main: no fragment of a shipped unit is pending Verify: `pytest tools/tests/test_lean_release_notes.py`
- Risk class: standard (the unit's committed file records no class).
- Independent review: qa-seat-BG2039-claude (qa) APPROVE (2026-12-16).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0733, on 2026-12-16 over fingerprint 38a0f2b268cdf87a.
- Report: RPT0064.

### BG2040: BG1993 did not converge in review: round 2 REJECT findings

- What changed: BG1993 did not converge in review: round 2 REJECT findings (2 points).
- Criteria passed:
  - AC1: Every finding the round 2 REJECT of BG1993 raised is closed on every path listed under Reach, not only where the reviewer saw it; each finding is its own criterion below Verify: `pytest tools/tests/test_test_noise.py::test_every_collected_module_has_a_noise_budget_entry`
  - AC2: The round 2 REJECT finding no longer holds: BLOCKING: [regression] The new test module `test_triage_scaffold` still has no entry in tools/test-noise-baseline.json, so `tools/tests/test_test_noise.py::test_every_collected_module_has_a_noise_budget_entry` (tools/tests/test\_test\_noise.py:508) is still red at HEAD 4bca92d28 ("1 collected test module(s) have no entry in tools/test-noise-baseline.json ...: test\_triage\_scaffold"), run in a detached worktree. The baseline's last change is 9a98fa988 (BG2033), origin/main has no fix, and the repair commit does not touch the file. Record the module at 0 in the baseline inside this unit and name tools/test-noise-baseline.json in Affects Verify: `pytest tools/tests/test_test_noise.py::test_every_collected_module_has_a_noise_budget_entry`
  - AC7: BG1993 AC1 still passes: Given a bug whose summary, steps or fix still holds a triage scaffold line, when validate reads it, then it reports the line Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_triage_scaffold.py::TriageScaffoldTests::test_validate_reports_an_unreplaced_scaffold_line`
  - AC8: BG1993 AC2 still passes: Given such a bug, when it is moved to Fixed, then the transition warns or refuses naming the field Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_triage_scaffold.py::TriageScaffoldTests::test_fixed_transition_names_an_unreplaced_scaffold_field`
- Criteria not ticked: AC3, AC4, AC5, AC6.
- Risk class: standard (the unit's committed file records no class).
- Independent review: qa-seat-BG2040-claude (qa) APPROVE (2026-12-16).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0733, on 2026-12-16 over fingerprint 38a0f2b268cdf87a.
- Report: RPT0064.

### BG2041: BG1987's selection headers make a help page that no test reads select a test module, so `test_precommit_selection` is red

- What changed: BG1987's selection headers make a help page that no test reads select a test module, so `test_precommit_selection` is red (2 points).
- Criteria passed:
  - AC1: A help page no test reads selects no test module Verify: `pytest tools/tests/test_precommit_selection.py`
  - AC2: The named test passes on main Verify: `pytest tools/tests/test_precommit_selection.py`
- Risk class: standard (the unit's committed file records no class).
- Independent review: qa-seat-BG2041-claude (qa) APPROVE (2026-12-16).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0733, on 2026-12-16 over fingerprint 38a0f2b268cdf87a.
- Report: RPT0064.

### BG2042: Filing a finding turns the tools suite red after BG2026's PRD refresh test, so `test_lean_release_notes` fails

- What changed: Filing a finding turns the tools suite red after BG2026's PRD refresh test, so `test_lean_release_notes` fails (2 points).
- Criteria passed:
  - AC1: Filing a finding never turns a frozen-notes or PRD test red Verify: `pytest tools/tests/test_lean_release_notes.py::FrozenNotesTests::test_filing_a_finding_reddens_no_test`
  - AC2: The named test passes on main Verify: `pytest tools/tests/test_lean_release_notes.py::FrozenNotesTests::test_filing_a_finding_reddens_no_test`
- Risk class: standard (the unit's committed file records no class).
- Independent review: qa-seat-BG2042-claude (qa) APPROVE (2026-12-16).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0733, on 2026-12-16 over fingerprint 38a0f2b268cdf87a.
- Report: RPT0064.

### BG2043: US0162 AC1 is a measured red criterion again since BG1999's review was recorded, so `test_lean_release_verify` fails

- What changed: US0162 AC1 is a measured red criterion again since BG1999's review was recorded, so `test_lean_release_verify` fails (2 points).
- Criteria passed:
  - AC1: Every measured red criterion passes or is retired Verify: `pytest tools/tests/test_lean_release_verify.py::ReleaseVerifyTests::test_the_measured_red_criteria_pass_or_are_retired`
  - AC2: The named test passes on main Verify: `pytest tools/tests/test_lean_release_verify.py::ReleaseVerifyTests::test_the_measured_red_criteria_pass_or_are_retired`
- Risk class: standard (the unit's committed file records no class).
- Independent review: qa-seat-BG2043-claude (qa) APPROVE (2026-12-16).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0733, on 2026-12-16 over fingerprint 38a0f2b268cdf87a.
- Report: RPT0064.

### BG2050: The review-currency anchor dates a commit in git's own %cI form, so two tests read red under git 2.43

- What changed: The review-currency anchor dates a commit in git's own %cI form, so two tests read red under git 2.43 (1 point).
- Criteria passed:
  - AC1: Given a commit whose committer date is in UTC, when `gate._anchor_prose_commit` dates it, then it returns the same `YYYY-MM-DDTHH:MM:SSZ` string whether git prints `%cI` as `+00:00` or as `Z` Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_review_current_sign_stamp.py::ReviewCurrentSignStampTests::test_the_anchor_date_does_not_depend_on_git_s_offset_spelling`
  - AC2: Given a host with git 2.43, when the review-currency stamp tests run, then they pass Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_review_current_sign_stamp.py`
  - AC3: Given a commit dated in a non-UTC offset, when the anchor is dated, then it is converted to the same instant in UTC, not merely respelled Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_review_current_sign_stamp.py::ReviewCurrentSignStampTests::test_a_non_utc_commit_date_is_converted_to_utc`
- Risk class: standard (the unit's committed file records no class).
- Independent review: qa-seat-BG2050-claude (qa) APPROVE (2026-12-16); Lena Marsh (product) APPROVE (2026-12-16).
- Known issues:
  - unpriced (close gap): BG2050: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG2050 --agent A`.
  - BG2053 (Low): BG2050's `_utc_stamp` names the wrong git version and leaves two branches unpinned - deferred, ruled by Claude for Darren Benson (operator), under D0732 and D0733.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0733, on 2026-12-16 over fingerprint 38a0f2b268cdf87a.
- Report: RPT0064.

### US1462: The retro's cost paragraph and sprint cost --anatomy lead with price-table dollars and label the weighted figure a comparison unit

- What changed: The retro's cost paragraph and sprint cost --anatomy lead with price-table dollars and label the weighted figure a comparison unit (3 points).
- Criteria passed:
  - AC1: Given a run with a harness capture, when `retro.py` writes its cost paragraph, then the paragraph opens with the run's estimated US dollars and dollars per point from the price table and states the weighted figure after them as a fixed-weight comparison unit, and a retro written before the change, whose paragraph opens `**Priced cost:`, is still read and rewritten by the retro's own parser. Fails on: the paragraph opening with weighted tokens, or an earlier retro's priced paragraph no longer found Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_cost_dollars_lead_retro.py::DollarsLeadTests::test_retro_cost_paragraph_leads_with_dollars_and_reads_an_earlier_retro`
  - AC2: Given a fixture session transcript on two models, when `sprint.py cost --anatomy` runs (text and `--format json`), then the head and the spend-by-role lines state each role's dollars from the price table first and name the weighted column as a fixed-weight comparison unit, and the `TOKEN_WEIGHTS` comment and `PRICED_LABEL` in `lib/run_state.py` no longer say the weights are what a token costs. Fails on: the anatomy head describing its figures as priced cost, or the comment still saying what one token of each component costs Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_cost_dollars_lead_retro.py::DollarsLeadTests::test_cost_anatomy_leads_with_dollars_and_the_weights_are_a_comparison_unit`
- Risk class: standard (the unit's committed file records no class).
- Independent review: qa-seat-US1462-claude (qa) APPROVE (2026-12-16).
- Known issues:
  - unpriced (close gap): US1462: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units US1462 --agent A`.
  - BG2071 (Low): US1462 cost wording and tests: unpriced-as-$0 mutant survives, role table has no dollars column, reference-retro and sprint-report template still say 'priced cost' - deferred, ruled by Claude for Darren Benson (operator), under D0732 and D0733.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0733, on 2026-12-16 over fingerprint 5433543f9a26a5bf.
- Report: RPT0065.

### BG2063: An older signed sprint report no longer re-renders to its twin after the Cost by role lede rewording

- What changed: An older signed sprint report no longer re-renders to its twin after the Cost by role lede rewording (1 point).
- Criteria passed:
  - AC1: A page signed before the rewording re-renders byte-identical to its twin. Given each older-page fixture the four report tests sign (solution review, cache writes, cache-read trend, change failure rate), when `render_markdown` re-renders it under today's templates, then it equals the twin it was signed over. Fails on: the re-render carrying the new lede for a page with no `dollar_cost_lead` rule mark Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_report_cache_writes.py::CacheWritesReportTests::test_no_split_reads_not_measured_and_an_older_page_renders`
  - AC2: The lede follows the rule mark, both branches pinned. Given a page carrying the `dollar_cost_lead` mark and one without it, when both are rendered to Markdown and HTML, then the marked page says "weighted comparison figure" and never "priced cost", and the unmarked page keeps "the role's priced cost". Fails on: either branch printing the other's wording Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_cost_dollars_lead.py::DollarsLeadTests::test_the_cost_by_role_lede_follows_the_rule_mark`
  - AC3: The other three older-page tests pass again. Fails on: any of them red Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_solution_review_report.py .claude/skills/sdlc-studio/scripts/tests/test_report_cache_read_trend.py .claude/skills/sdlc-studio/scripts/tests/test_report_change_failure_rate.py`
- Risk class: standard (the unit's committed file records no class).
- Independent review: qa-seat-BG2063-claude (qa) APPROVE (2026-12-16).
- Known issues:
  - unpriced (close gap): BG2063: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG2063 --agent A`.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0733, on 2026-12-16 over fingerprint 5433543f9a26a5bf.
- Report: RPT0065.

### BG2048: BG1971 did not converge in review: round 2 REJECT findings

- What changed: BG1971 did not converge in review: round 2 REJECT findings (2 points).
- Criteria passed: none ticked.
- Criteria not ticked: AC1, AC2, AC3, AC4, AC5, AC6, AC7, AC8, AC9.
- Risk class: standard (the unit's committed file records no class).
- Independent review: qa-seat-BG2048-claude (qa) APPROVE (2026-12-17); eng-seat-BG2048-claude (engineering) APPROVE (2026-12-17).
- Known issues:
  - BG2048 (Low): BG1971 did not converge in review: round 2 REJECT findings - deferred, ruled by Claude for Darren Benson (operator), under D0732 and D0733.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0733, on 2026-12-17 over fingerprint 8745c9bb88f3bc94.
- Report: RPT0066.

### BG2059: BG2031 did not converge in review: round 2 REJECT findings

- What changed: BG2031 did not converge in review: round 2 REJECT findings (1 point).
- Criteria passed:
  - AC1: Every finding the round 2 REJECT of BG2031 raised is closed on every path listed under Reach, not only where the reviewer saw it; each finding is its own criterion below Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_brief_reach.py::CapRejectInvariantTests`
  - AC4: BG2031 AC1 still passes: A REJECT at the review cap never moves its unit, whatever exit path the record took Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_brief_reach.py::test_a_carry_failed_cap_reject_moves_the_unit_by_no_route`
  - AC5: BG2031 AC2 still passes: lane accept after a CarryFailed cap REJECT leaves the unit In Progress and prints the carry instruction Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_brief_reach.py::test_carry_failed_cap_reject_does_not_move_the_unit`
  - AC6: BG2031 AC3 still passes: Given a cap REJECT whose carry failed, when `critic.coverage_state` reads the unit, then it does not read approved, so `transition.py set <bug> Fixed` and the close's stop-ship predicate refuse it as lane accept does Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_brief_reach.py::test_a_carry_failed_cap_reject_moves_the_unit_by_no_route`
- Criteria not ticked: AC2, AC3.
- Risk class: standard (the unit's committed file records no class).
- Independent review: qa-seat-BG2059-claude (qa) APPROVE (2026-12-17).
- Known issues:
  - BG2059 (Low): BG2031 did not converge in review: round 2 REJECT findings - deferred, ruled by Claude for Darren Benson (operator), under D0732 and D0733.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0733, on 2026-12-17 over fingerprint 8745c9bb88f3bc94.
- Report: RPT0066.

### BG2062: BG1945 did not pass its full-tier review: the close preview says CLEAN and STOP in one pass, and a test still calls a carried step a refusal

- What changed: BG1945 did not pass its full-tier review: the close preview says CLEAN and STOP in one pass, and a test still calls a carried step a refusal (3 points).
- Criteria passed:
  - AC1: A close preview that says STOP never also says every prerequisite is met or the dry run is clean. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_close_dry_run_nonblocking.py::CloseDryRunStopTests::test_a_stop_preview_is_never_also_clean`
  - AC2: The behaviour described is corrected: BG1945 reached Fixed on a light-tier round-two APPROVE, but its Affects were widened after that review, so its risk band needs a full-tier review, and the... Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_close_dry_run_nonblocking.py::CloseDryRunStopTests::test_a_stop_preview_is_never_also_clean`
  - AC3: Following the recorded steps no longer reproduces the defect: Run `sprint.py close --dry-run` on a fixture whose git identity changed since the plan: the output says CLEAN and then STOP, exit 1. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_close_dry_run_nonblocking.py::CloseDryRunStopTests::test_identity_change_stop_is_not_reported_clean`
  - AC4: The proposed fix lands, pinned by a test: Fold the identity and batch-repair stops into `close_dry_run`'s result so `clean` is false and the prerequisites line does not claim them met; re-rule the... Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_sprint.py::InertVerifierRepairTests::test_no_action_step_refuses_so_every_step_is_evaluated`
- Risk class: standard (the unit's committed file records no class).
- Independent review: qa-seat-BG2062-claude (qa) APPROVE (2026-12-17).
- Known issues:
  - BG2062 (Low): BG1945 did not pass its full-tier review: the close preview says CLEAN and STOP in one pass, and a test still calls a carried step a refusal - deferred, ruled by Claude for Darren Benson (operator), under D0732 and D0733.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0733, on 2026-12-17 over fingerprint 8745c9bb88f3bc94.
- Report: RPT0066.

### BG1971: The carve-out's code reader still over-reads indented heading and break lines, its lazy-continuation guard is unpinned, and the BG1927 fragment over-claims

- What changed: The carve-out's code reader still over-reads indented heading and break lines, its lazy-continuation guard is unpinned, and the BG1927 fragment over-claims (2 points).
- Criteria passed: none ticked.
- Criteria not ticked: AC1, AC2, AC3.
- Risk class: standard (the unit's committed file records no class).
- Independent review: qa-seat-BG1971-claude (qa) APPROVE (2026-12-17).
- Known issues:
  - BG2048 (Low): BG1971 did not converge in review: round 2 REJECT findings - deferred, ruled by Claude for Darren Benson (operator), under D0732 and D0733.
  - BG2061 (Low): BG1971 re-created the shipped BG1927 fragment, and no check stops a consumed fragment coming back - deferred, ruled by Claude for Darren Benson (operator), under D0732 and D0733.
  - unpriced (close gap): BG1971: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1971 --agent A`.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0733, on 2026-12-17 over fingerprint 8745c9bb88f3bc94.
- Report: RPT0066.

### BG1993: A triaged bug can reach Fixed with its triage scaffold lines unreplaced

- What changed: A triaged bug can reach Fixed with its triage scaffold lines unreplaced (2 points).
- Criteria passed: none ticked.
- Criteria not ticked: AC1, AC2.
- Risk class: standard (the unit's committed file records no class).
- Independent review: qa-seat-BG1993-claude (qa) APPROVE (2026-12-17).
- Known issues:
  - unpriced (close gap): BG1993: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1993 --agent A`.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0733, on 2026-12-17 over fingerprint 8745c9bb88f3bc94.
- Report: RPT0066.

### BG2031: The outside-reach accept route runs on any lanes.accept failure, so a CarryFailed cap REJECT can move the unit

- What changed: The outside-reach accept route runs on any lanes.accept failure, so a CarryFailed cap REJECT can move the unit (1 point).
- Criteria passed: none ticked.
- Criteria not ticked: AC1, AC2, AC3.
- Risk class: standard (the unit's committed file records no class).
- Independent review: qa-seat-BG2031-claude (qa) APPROVE (2026-12-17).
- Known issues:
  - BG2059 (Low): BG2031 did not converge in review: round 2 REJECT findings - deferred, ruled by Claude for Darren Benson (operator), under D0732 and D0733.
  - unpriced (close gap): BG2031: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG2031 --agent A`.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0733, on 2026-12-17 over fingerprint 8745c9bb88f3bc94.
- Report: RPT0066.

### BG2032: A bug edited to drop its Reach heading and invariant label escapes all three bug rules with no record

- What changed: A bug edited to drop its Reach heading and invariant label escapes all three bug rules with no record (1 point).
- Criteria passed: none ticked.
- Criteria not ticked: AC1, AC2.
- Risk class: standard (the unit's committed file records no class).
- Independent review: qa-seat-BG2032-claude (qa) APPROVE (2026-12-17).
- Known issues:
  - BG2044 (Low): BG2032 did not converge in review: round 2 REJECT findings - deferred, ruled by Claude for Darren Benson (operator), under D0732 and D0733.
  - unpriced (close gap): BG2032: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG2032 --agent A`.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0733, on 2026-12-17 over fingerprint 8745c9bb88f3bc94.
- Report: RPT0066.

### BG2036: `test_lane_land`'s several-units transcript split test flaked on CI: land exited 0 but priced no return

- What changed: `test_lane_land`'s several-units transcript split test flaked on CI: land exited 0 but priced no return (1 point).
- Criteria passed:
  - AC1: A land test that prices a builder transcript passes or fails the same way on every run Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_lane_land.py::LandPricesTheBuilderTests::test_a_lane_of_several_units_prices_its_transcript_the_same_on_every_run`
  - AC2: The behaviour described is corrected: `LandPricesTheBuilderTests.test_a_lane_of_several_units_splits_its_one_transcript_by_points` failed in CI run 49681561385 (commit 509504953, skill-suite shard... Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_lane_land.py::LandPricesTheBuilderTests::test_a_lane_of_several_units_prices_its_transcript_the_same_on_every_run`
  - AC3: Following the recorded steps no longer reproduces the defect: Run the skill suite's shard 2 on CI under coverage; the test fails intermittently with 'AssertionError: 1 != 0' at `test_lane_land.py`:1625 Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_lane_land.py::LandPricesTheBuilderTests::test_a_lane_of_several_units_prices_its_transcript_the_same_on_every_run`
  - AC4: The proposed fix lands, pinned by a test: Find what the land's transcript pricing reads that differs between runs (transcript lookup, clock or parallel-worker state) and make the fixture deterministic Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_lane_land.py::LandPricesTheBuilderTests::test_a_lane_of_several_units_prices_its_transcript_the_same_on_every_run`
- Risk class: standard (the unit's committed file records no class).
- Independent review: qa-seat-BG2036-claude (qa) APPROVE (2026-12-17).
- Known issues:
  - BG2036 (Low): `test_lane_land`'s several-units transcript split test flaked on CI: land exited 0 but priced no return - deferred, ruled by Claude for Darren Benson (operator), under D0732 and D0733.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0733, on 2026-12-17 over fingerprint 8745c9bb88f3bc94.
- Report: RPT0066.

### BG2037: sprint drive builds a unit that sprint decision defer --block holds Blocked

- What changed: sprint drive builds a unit that sprint decision defer --block holds Blocked (2 points).
- Criteria passed:
  - AC1: No command that starts a unit's build starts one the run holds Blocked Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_sprint_drive.py::SprintDriveTests::test_drive_starts_no_build_for_a_unit_the_run_holds_blocked`
  - AC2: The behaviour described is corrected: RUN-01M9Y2N9 deferred BG1945 with `sprint decision defer --block` (it waits on CR0786's ruling, and the run state lists it in `blocked_units`), but `sprint...` Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_sprint_drive.py::SprintDriveTests::test_drive_starts_no_build_for_a_unit_the_run_holds_blocked`
  - AC3: Following the recorded steps no longer reproduces the defect: Defer a unit with sprint decision defer --block, then run sprint drive --harness claude on the wave holding it Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_sprint_drive.py::SprintDriveTests::test_drive_starts_no_build_for_a_unit_the_run_holds_blocked`
  - AC4: The proposed fix lands, pinned by a test: Have drive skip a unit listed in the run's `blocked_units`, printing that it is held for a decision Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_sprint_drive.py::SprintDriveTests::test_drive_starts_no_build_for_a_unit_the_run_holds_blocked`
- Risk class: standard (the unit's committed file records no class).
- Independent review: qa-seat-BG2037-claude (qa) APPROVE (2026-12-17).
- Known issues:
  - BG2037 (Low): sprint drive builds a unit that sprint decision defer --block holds Blocked - deferred, ruled by Claude for Darren Benson (operator), under D0732 and D0733.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0733, on 2026-12-17 over fingerprint 8745c9bb88f3bc94.
- Report: RPT0066.

### BG2038: `reconcile._owned_columns` calls `conventions.status_column`, which has never existed, so status aliases are never kept out of field projection

- What changed: `reconcile._owned_columns` calls `conventions.status_column`, which has never existed, so status aliases are never kept out of field projection (1 point).
- Criteria passed:
  - AC1: Every reconcile writer leaves a status alias column alone Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_reconcile.py::StatusAliasColumnTests::test_a_status_alias_column_is_never_projected_into`
  - AC2: The behaviour described is corrected: `reconcile._owned_columns` calls `conventions.status_column(repo_root)`, a function that was never defined (`git log -S "def status_column"` on conventions.py... Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_reconcile.py::StatusAliasColumnTests::test_a_status_alias_column_is_never_projected_into`
  - AC3: Following the recorded steps no longer reproduces the defect: Configure a status alias column beside a literal Status column in an index and run reconcile.py fields; the alias column is projected Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_reconcile.py::StatusAliasColumnTests::test_a_status_alias_column_is_never_projected_into`
  - AC4: The proposed fix lands, pinned by a test: Call `conventions.status_aliases` in `_owned_columns` and pin it with a test Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_reconcile.py::StatusAliasColumnTests::test_a_status_alias_column_is_never_projected_into`
- Risk class: standard (the unit's committed file records no class).
- Independent review: qa-seat-BG2038-claude (qa) APPROVE (2026-12-17).
- Known issues:
  - BG2038 (Low): `reconcile._owned_columns` calls `conventions.status_column`, which has never existed, so status aliases are never kept out of field projection - deferred, ruled by Claude for Darren Benson (operator), under D0732 and D0733.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0733, on 2026-12-17 over fingerprint 8745c9bb88f3bc94.
- Report: RPT0066.

### BG2044: BG2032 did not converge in review: round 2 REJECT findings

- What changed: BG2032 did not converge in review: round 2 REJECT findings (1 point).
- Criteria passed:
  - AC1: Every finding the round 2 REJECT of BG2032 raised is closed on every path listed under Reach, not only where the reviewer saw it; each finding is its own criterion below Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_validate_bug_reach.py::StrippedBugInvariantTests`
  - AC6: BG2032 AC1 still passes: A bug written by the current writer stays judged by the reach, invariant and origin rules whatever is later removed from its body Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_validate_bug_reach.py::test_a_stripped_current_writer_bug_is_still_judged`
  - AC7: BG2032 AC2 still passes: A current-writer bug with its Reach heading, invariant label and Origin line removed is reported by validate.py check Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_validate_bug_reach.py::test_a_stripped_current_writer_bug_is_still_judged`
- Criteria not ticked: AC2, AC3, AC4, AC5.
- Risk class: standard (the unit's committed file records no class).
- Independent review: qa-seat-BG2044-claude (qa) APPROVE (2026-12-17).
- Known issues:
  - BG2044 (Low): BG2032 did not converge in review: round 2 REJECT findings - deferred, ruled by Claude for Darren Benson (operator), under D0732 and D0733.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0733, on 2026-12-17 over fingerprint 8745c9bb88f3bc94.
- Report: RPT0066.

### BG2045: drive's paperwork commit is refused by repo-writes while its own parallel builders write under the lane worktrees

- What changed: drive's paperwork commit is refused by repo-writes while its own parallel builders write under the lane worktrees (2 points).
- Criteria passed:
  - AC1: A drive's own builders never cause its paperwork commit to be refused Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_gate.py::RepoWritesInvariantTests`
- Criteria not ticked: AC2.
- Risk class: standard (the unit's committed file records no class).
- Independent review: qa-seat-BG2045-claude (qa) APPROVE (2026-12-17); eng-seat-BG2045-claude (engineering) APPROVE (2026-12-17).
- Known issues:
  - BG2045 (Low): drive's paperwork commit is refused by repo-writes while its own parallel builders write under the lane worktrees - deferred, ruled by Claude for Darren Benson (operator), under D0732 and D0733.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0733, on 2026-12-17 over fingerprint 8745c9bb88f3bc94.
- Report: RPT0066.

### BG2046: lane builders omit the Changelog: none line and the Refs trailers, so their lands are refused on message-refs

- What changed: lane builders omit the Changelog: none line and the Refs trailers, so their lands are refused on message-refs (1 point).
- Criteria passed:
  - AC1: A builder briefed by the lane writes a commit message the message-refs lane accepts Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_lane_builder_brief.py::CommitMessageInvariantTests`
- Criteria not ticked: AC2.
- Risk class: standard (the unit's committed file records no class).
- Independent review: qa-seat-BG2046-claude (qa) APPROVE (2026-12-17).
- Known issues:
  - BG2046 (Low): lane builders omit the Changelog: none line and the Refs trailers, so their lands are refused on message-refs - deferred, ruled by Claude for Darren Benson (operator), under D0732 and D0733.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0733, on 2026-12-17 over fingerprint 8745c9bb88f3bc94.
- Report: RPT0066.

### BG2047: critic record refuses verdict-file findings in the forms reviewers write: a trailing origin tag, an escaped semicolon, a tag on a new line

- What changed: critic record refuses verdict-file findings in the forms reviewers write: a trailing origin tag, an escaped semicolon, a tag on a new line (2 points).
- Criteria passed: none ticked.
- Criteria not ticked: AC1, AC2, AC3.
- Risk class: standard (the unit's committed file records no class).
- Independent review: qa-seat-BG2047-claude (qa) APPROVE (2026-12-17).
- Known issues:
  - BG2047 (Low): critic record refuses verdict-file findings in the forms reviewers write: a trailing origin tag, an escaped semicolon, a tag on a new line - deferred, ruled by Claude for Darren Benson (operator), under D0732 and D0733.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0733, on 2026-12-17 over fingerprint 8745c9bb88f3bc94.
- Report: RPT0066.

### BG2051: BG0792 AC1 still states the 300 s release ceiling that BG1998 moved to 900

- What changed: BG0792 AC1 still states the 300 s release ceiling that BG1998 moved to 900 (1 point).
- Criteria passed:
  - AC2: The behaviour described is corrected: BG0792 AC1, a Fixed bug, reads "its per-verifier ceiling is 300 s, CI's measured figure", while its Verify target... Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_lean_release_verify_ceiling.py::ReleaseVerifyCeilingTests::test_the_verify_ceiling_defaults_to_the_gate_host_figure`
  - AC3: Following the recorded steps no longer reproduces the defect: Read sdlc-studio/bugs/BG0792 AC1 and `test_lean_release_verify_ceiling.py`::`test_the_verify_ceiling_defaults_to_ci_s_figure`. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_lean_release_verify_ceiling.py::ReleaseVerifyCeilingTests::test_the_verify_ceiling_defaults_to_the_gate_host_figure`
  - AC4: The proposed fix lands, pinned by a test: Re-rule BG0792 AC1 to the 900 s gate-host ceiling with a revision row naming BG1998, and rename the test to what it asserts, moving BG0792's Verify line with... Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_lean_release_verify_ceiling.py::ReleaseVerifyCeilingTests::test_the_verify_ceiling_defaults_to_the_gate_host_figure`
- Criteria not ticked: AC1.
- Risk class: standard (the unit's committed file records no class).
- Independent review: qa-seat-BG2051-claude (qa) APPROVE (2026-12-17).
- Known issues:
  - BG2051 (Low): BG0792 AC1 still states the 300 s release ceiling that BG1998 moved to 900 - deferred, ruled by Claude for Darren Benson (operator), under D0732 and D0733.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0733, on 2026-12-17 over fingerprint 8745c9bb88f3bc94.
- Report: RPT0066.

### BG2052: The lane-land verify ceiling of 300 s records no measurement, so a slow criterion reads red at landing

- What changed: The lane-land verify ceiling of 300 s records no measurement, so a slow criterion reads red at landing (2 points).
- Criteria passed: none ticked.
- Criteria not ticked: AC1, AC2, AC3, AC4.
- Risk class: standard (the unit's committed file records no class).
- Independent review: qa-seat-BG2052-claude (qa) APPROVE (2026-12-17).
- Known issues:
  - BG2052 (Low): The lane-land verify ceiling of 300 s records no measurement, so a slow criterion reads red at landing - deferred, ruled by Claude for Darren Benson (operator), under D0732 and D0733.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0733, on 2026-12-17 over fingerprint 8745c9bb88f3bc94.
- Report: RPT0066.

### BG2053: BG2050's `_utc_stamp` names the wrong git version and leaves two branches unpinned

- What changed: BG2050's `_utc_stamp` names the wrong git version and leaves two branches unpinned (1 point).
- Criteria passed: none ticked.
- Criteria not ticked: AC1, AC2, AC3, AC4.
- Risk class: standard (the unit's committed file records no class).
- Independent review: qa-seat-BG2053-claude (qa) APPROVE (2026-12-17).
- Known issues:
  - BG2053 (Low): BG2050's `_utc_stamp` names the wrong git version and leaves two branches unpinned - deferred, ruled by Claude for Darren Benson (operator), under D0732 and D0733.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0733, on 2026-12-17 over fingerprint 8745c9bb88f3bc94.
- Report: RPT0066.

### BG2054: sprint breakdown tracebacks on a sprint-plan.json that is valid JSON but not an object

- What changed: sprint breakdown tracebacks on a sprint-plan.json that is valid JSON but not an object (1 point).
- Criteria passed:
  - AC1: No worklist reader tracebacks on a plan file it cannot use. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_close_stop_rule.py::WorklistStopRuleTests::test_breakdown_on_a_plan_that_is_not_an_object_refuses_without_a_traceback`
  - AC2: The behaviour described is corrected: BG2030's `_reader_takes_low` calls `plan.get` on whatever `read_json` returns (sprint.py), so a sprint-plan.json holding `[]` makes `breakdown --worklist...` Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_close_stop_rule.py::WorklistStopRuleTests::test_breakdown_on_a_plan_that_is_not_an_object_refuses_without_a_traceback`
  - AC3: Following the recorded steps no longer reproduces the defect: Write `[]` to sdlc-studio/.local/sprint-plan.json and run `sprint.py breakdown --worklist RPT0001`. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_close_stop_rule.py::WorklistStopRuleTests::test_breakdown_on_a_plan_that_is_not_an_object_refuses_without_a_traceback`
  - AC4: The proposed fix lands, pinned by a test: Guard with `isinstance(plan, dict)` and treat anything else as no plan; pin it and a mixed-case report id. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_close_stop_rule.py::WorklistStopRuleTests::test_breakdown_on_a_plan_that_is_not_an_object_refuses_without_a_traceback`
- Risk class: standard (the unit's committed file records no class).
- Independent review: qa-seat-BG2054-claude (qa) APPROVE (2026-12-17).
- Known issues:
  - BG2054 (Low): sprint breakdown tracebacks on a sprint-plan.json that is valid JSON but not an object - deferred, ruled by Claude for Darren Benson (operator), under D0732 and D0733.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0733, on 2026-12-17 over fingerprint 8745c9bb88f3bc94.
- Report: RPT0066.

### BG2055: No test pins an `SDLC_VERIFY_TIMEOUT` override above the release gate's 900 s default

- What changed: No test pins an `SDLC_VERIFY_TIMEOUT` override above the release gate's 900 s default (1 point).
- Criteria passed:
  - AC1: An `SDLC_VERIFY_TIMEOUT` override above or below the default is the ceiling the release gate applies. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_gate.py::VerifyTimeoutOverrideTests::test_an_override_above_the_default_is_the_ceiling`
  - AC2: The behaviour described is corrected: BG1998 raised gate.py's `VERIFY_TIMEOUT` to 900, so every override the suite passes (1, 10, 45, 600) is below the default. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_gate.py::VerifyTimeoutOverrideTests::test_an_override_above_the_default_is_the_ceiling`
  - AC3: Following the recorded steps no longer reproduces the defect: Apply the min() mutant in gate.py `_verify_timeout` and run VerifyTimeoutOverrideTests and `test_remote_gate_release.py`: both pass. Verify: `pytest tools/tests/test_remote_gate_release.py::RemoteReleaseGateTests::test_an_override_above_the_default_reaches_the_release_gate`
  - AC4: The proposed fix lands, pinned by a test: Add an override above the default (1200) to VerifyTimeoutOverrideTests and to the remote-gate release test, and have the coverage test check that the measured... Verify: `pytest tools/tests/test_lint_workflow_coverage.py::ReleaseGateCeilingTests::test_the_measured_line_names_a_criterion_that_exists`
- Risk class: standard (the unit's committed file records no class).
- Independent review: qa-seat-BG2055-claude (qa) APPROVE (2026-12-17).
- Known issues:
  - BG2055 (Low): No test pins an `SDLC_VERIFY_TIMEOUT` override above the release gate's 900 s default - deferred, ruled by Claude for Darren Benson (operator), under D0732 and D0733.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0733, on 2026-12-17 over fingerprint 8745c9bb88f3bc94.
- Report: RPT0066.

### BG2056: The carve-out reader excuses a key after a non-1 item that follows a lazy line under an unclosed comment item

- What changed: The carve-out reader excuses a key after a non-1 item that follows a lazy line under an unclosed comment item (2 points).
- Criteria passed:
  - AC1: The carve-out reader excuses no key line that CommonMark reads as code. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_gate.py::FencedLinesContainerTests::test_a_key_after_a_non_1_item_under_a_lazy_line_in_an_unclosed_comment_is_code`
  - AC2: The behaviour described is corrected: After an unclosed HTML comment opened on a list item and a lazy `text` line, a non-1 ordered item such as `2) ## h` opens a new list in CommonMark... Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_gate.py::FencedLinesContainerTests::test_a_key_after_a_non_1_item_under_a_lazy_line_in_an_unclosed_comment_is_code`
  - AC3: Following the recorded steps no longer reproduces the defect: Run gate's `_fenced_lines` over the four-line example and compare with markdown-it: markdown-it reads the key as indented code, the reader excuses it. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_gate.py::FencedLinesContainerTests::test_a_key_after_a_non_1_item_under_a_lazy_line_in_an_unclosed_comment_is_code`
  - AC4: The proposed fix lands, pinned by a test: Treat a lazy continuation line under an unclosed comment as ending the paragraph for the non-1 item rule, matching CommonMark, and add the family to the... Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_gate.py::FencedLinesContainerTests::test_a_key_after_a_non_1_item_under_a_lazy_line_in_an_unclosed_comment_is_code`
- Risk class: standard (the unit's committed file records no class).
- Independent review: qa-seat-BG2056-claude (qa) APPROVE (2026-12-17); eng-seat-BG2056-claude (engineering) APPROVE (2026-12-17).
- Known issues:
  - BG2056 (Low): The carve-out reader excuses a key after a non-1 item that follows a lazy line under an unclosed comment item - deferred, ruled by Claude for Darren Benson (operator), under D0732 and D0733.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0733, on 2026-12-17 over fingerprint 8745c9bb88f3bc94.
- Report: RPT0066.

### BG2058: The carve-out reader opens a non-1 ordered list under paragraph text that does not start with a letter or digit

- What changed: The carve-out reader opens a non-1 ordered list under paragraph text that does not start with a letter or digit (2 points).
- Criteria passed:
  - AC1: The carve-out reader excuses no key line that CommonMark reads as code. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_gate.py::FencedLinesContainerTests::test_a_non_1_item_under_non_alphanumeric_paragraph_text_does_not_open_a_list`
  - AC2: The behaviour described is corrected: CommonMark lets only a list starting at 1 interrupt a paragraph, but gate.py's carve-out reader opens a non-1 ordered item straight under paragraph text whose... Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_gate.py::FencedLinesContainerTests::test_a_non_1_item_under_non_alphanumeric_paragraph_text_does_not_open_a_list`
  - AC3: Following the recorded steps no longer reproduces the defect: Run gate's carve-out over the four-line example and compare with markdown-it. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_gate.py::FencedLinesContainerTests::test_a_non_1_item_under_non_alphanumeric_paragraph_text_does_not_open_a_list`
  - AC4: The proposed fix lands, pinned by a test: Decide paragraph continuation for a non-1 item by whether a paragraph is open, not by the first character of the line above, and pin the emphasis, code-span... Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_gate.py::FencedLinesContainerTests::test_a_non_1_item_under_non_alphanumeric_paragraph_text_does_not_open_a_list`
- Risk class: standard (the unit's committed file records no class).
- Independent review: qa-seat-BG2058-claude (qa) APPROVE (2026-12-17); eng-seat-BG2058-claude (engineering) APPROVE (2026-12-17).
- Known issues:
  - BG2058 (Low): The carve-out reader opens a non-1 ordered list under paragraph text that does not start with a letter or digit - deferred, ruled by Claude for Darren Benson (operator), under D0732 and D0733.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0733, on 2026-12-17 over fingerprint 8745c9bb88f3bc94.
- Report: RPT0066.

### BG2060: A unit reviewed while dropped from the batch and then re-added reads unreviewed at the close

- What changed: A unit reviewed while dropped from the batch and then re-added reads unreviewed at the close (2 points).
- Criteria passed:
  - AC1: An independent verdict recorded for a unit's current delivery covers it at the close, whether or not the batch held it at the moment of recording. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_critic.py::ReviewBaseForDroppedUnitTests::test_a_verdict_recorded_while_the_unit_was_out_of_the_batch_covers_it_at_close`
  - AC2: The behaviour described is corrected: critic.py record fixes a unit's `REVIEW_BASE` only while the open run's batch holds it (`_mark_review_base`). Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_critic.py::ReviewBaseForDroppedUnitTests::test_a_verdict_recorded_while_the_unit_was_out_of_the_batch_covers_it_at_close`
  - AC3: Following the recorded steps no longer reproduces the defect: Drop a unit from an open run's batch, record its APPROVE with critic.py record, re-add it with sprint batch add, then run `sprint.py close --dry-run`: the unit... Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_sprint.py::BatchReaddReviewBaseTests::test_close_dry_run_after_a_batch_re_add_reports_the_unit_reviewed`
  - AC4: The proposed fix lands, pinned by a test: When batch add re-admits a unit whose delivery verdict was recorded while it was out of the batch, fix its `REVIEW_BASE` at the rows that precede that... Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_sprint.py::BatchReaddReviewBaseTests::test_close_dry_run_after_a_batch_re_add_reports_the_unit_reviewed`
- Risk class: standard (the unit's committed file records no class).
- Independent review: qa-seat-BG2060-claude (qa) APPROVE (2026-12-17).
- Known issues:
  - BG2060 (Low): A unit reviewed while dropped from the batch and then re-added reads unreviewed at the close - deferred, ruled by Claude for Darren Benson (operator), under D0732 and D0733.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0733, on 2026-12-17 over fingerprint 8745c9bb88f3bc94.
- Report: RPT0066.

### BG2061: BG1971 re-created the shipped BG1927 fragment, and no check stops a consumed fragment coming back

- What changed: BG1971 re-created the shipped BG1927 fragment, and no check stops a consumed fragment coming back (2 points).
- Criteria passed:
  - AC1: No pending changelog fragment names a unit a released CHANGELOG section already carries. Verify: `pytest tools/tests/test_lean_release_notes.py::ConsumedFragmentTests::test_no_pending_fragment_names_a_unit_a_released_section_carries`
  - AC2: The behaviour described is corrected: 749819f93 (BG1971) re-created changelog.d/BG1927.md after the v6.6.2 cut (aa52af685) consumed it, and BG1927's entry already sits in CHANGELOG.md's 6.6.2... Verify: `pytest tools/tests/test_lean_release_notes.py::ConsumedFragmentTests::test_no_pending_fragment_names_a_unit_a_released_section_carries`
  - AC3: Following the recorded steps no longer reproduces the defect: `git log --format=%h -- changelog.d/BG1927.md` shows aa52af685 deleting it and 749819f93 re-creating it; `pytest tools/tests/test_lean_release_notes.py` passes. Verify: `pytest tools/tests/test_lean_release_notes.py::ConsumedFragmentTests::test_no_pending_fragment_names_a_unit_a_released_section_carries`
  - AC4: The proposed fix lands, pinned by a test: Move BG1927.md's text to a BG1971 fragment, take BG1927.md out of BG1971's and BG2048's Affects, and add a general test: no pending fragment's stem was deleted... Verify: `pytest tools/tests/test_lean_release_notes.py::ConsumedFragmentTests::test_no_pending_fragment_names_a_unit_a_released_section_carries`
- Risk class: standard (the unit's committed file records no class).
- Independent review: qa-seat-BG2061-claude (qa) APPROVE (2026-12-17).
- Known issues:
  - BG2061 (Low): BG1971 re-created the shipped BG1927 fragment, and no check stops a consumed fragment coming back - deferred, ruled by Claude for Darren Benson (operator), under D0732 and D0733.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0733, on 2026-12-17 over fingerprint 8745c9bb88f3bc94.
- Report: RPT0066.

### BG2064: help/status.md still shows the old four-pillar Visual Dashboard example and a Code table that status.py dashboard no longer prints

- What changed: help/status.md still shows the old four-pillar Visual Dashboard example and a Code table that status.py dashboard no longer prints (1 point).
- Criteria passed: none ticked.
- Criteria not ticked: AC1, AC2.
- Risk class: standard (the unit's committed file records no class).
- Independent review: qa-seat-BG2064-claude (qa) APPROVE (2026-12-17).
- Known issues:
  - BG2064 (Low): help/status.md still shows the old four-pillar Visual Dashboard example and a Code table that status.py dashboard no longer prints - deferred, ruled by Claude for Darren Benson (operator), under D0732 and D0733.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0733, on 2026-12-17 over fingerprint 8745c9bb88f3bc94.
- Report: RPT0066.

### BG2065: `repo_map` blast gives a wrong caller line for unparseable Python and for a file holding a form feed

- What changed: `repo_map` blast gives a wrong caller line for unparseable Python and for a file holding a form feed (2 points).
- Criteria passed:
  - AC1: A blast-radius caller entry names the 1-based line of the import, counted in newlines only, for every Python file the map holds, parseable or not. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_repo_map_blast.py::BlastLineTests`
  - AC2: Given a Python caller with a form feed above its import, when blast prints, then the Callers line is the import's own line Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_repo_map_blast.py::BlastLineTests::test_a_form_feed_does_not_shift_the_caller_line`
  - AC3: Given a Python caller that does not parse, with a comment naming the module above the import, when blast prints, then the line is the import's, not the comment's Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_repo_map_blast.py::BlastLineTests::test_an_unparseable_caller_names_its_import_line`
- Risk class: standard (the unit's committed file records no class).
- Independent review: qa-seat-BG2065-claude (qa) APPROVE (2026-12-17).
- Known issues:
  - BG2065 (Low): `repo_map` blast gives a wrong caller line for unparseable Python and for a file holding a form feed - deferred, ruled by Claude for Darren Benson (operator), under D0732 and D0733.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0733, on 2026-12-17 over fingerprint 8745c9bb88f3bc94.
- Report: RPT0066.

### BG2066: The committed evidence-pack-6.6.3.md predates the risk-class grouping and the `evidence_schema` stamp (stale since 583f3f92b)

- What changed: The committed evidence-pack-6.6.3.md predates the risk-class grouping and the `evidence_schema` stamp (stale since 583f3f92b) (1 point).
- Criteria passed:
  - AC1: The committed 6.6.3 evidence pack either matches the layout `evidence_pack.py` writes now or states that it is the earlier layout. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_evidence_annex_pack.py::PackAnnexTests`
  - AC2: Given the committed 6.6.3 pack, when `release_cut.py evidence-pack` reports on it, then the pack is current or carries a line naming it as the earlier layout Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_evidence_annex_pack.py::PackAnnexTests::test_the_committed_663_pack_is_current_or_marked`
- Risk class: standard (the unit's committed file records no class).
- Independent review: qa-seat-BG2066-claude (qa) APPROVE (2026-12-17).
- Known issues:
  - BG2066 (Low): The committed evidence-pack-6.6.3.md predates the risk-class grouping and the `evidence_schema` stamp (stale since 583f3f92b) - deferred, ruled by Claude for Darren Benson (operator), under D0732 and D0733.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0733, on 2026-12-17 over fingerprint 8745c9bb88f3bc94.
- Report: RPT0066.

### BG2067: US1252 annex-conformance test leaves three mutants alive: no-priority issue form, the no-delivery Changes row, conditional rows

- What changed: US1252 annex-conformance test leaves three mutants alive: no-priority issue form, the no-delivery Changes row, conditional rows (2 points).
- Criteria passed:
  - AC1: Each claim the annex's evidence-pack tables make (issue form, always-written rows, conditional rows) fails the conformance test when the pack contradicts it. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_evidence_annex_pack.py::PackAnnexGapTests`
  - AC2: Given an issue with no priority, when the pack is written, then its line has no parentheses, asserted exactly Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_evidence_annex_pack.py::PackAnnexGapTests::test_an_issue_without_a_priority_has_no_parentheses`
  - AC3: Given a pack for a release that delivers no units, when it is read against the annex, then the Changes row's no-delivery form is checked Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_evidence_annex_pack.py::PackAnnexGapTests::test_a_pack_with_no_delivery_conforms_to_the_annex`
  - AC4: Given a pack whose condition for a conditional row fails, when read against the annex, then the row is absent Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_evidence_annex_pack.py::PackAnnexGapTests::test_conditional_rows_are_absent_when_their_condition_fails`
- Risk class: standard (the unit's committed file records no class).
- Independent review: qa-seat-BG2067-claude (qa) APPROVE (2026-12-17).
- Known issues:
  - BG2067 (Low): US1252 annex-conformance test leaves three mutants alive: no-priority issue form, the no-delivery Changes row, conditional rows - deferred, ruled by Claude for Darren Benson (operator), under D0732 and D0733.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0733, on 2026-12-17 over fingerprint 8745c9bb88f3bc94.
- Report: RPT0066.

### BG2068: status.py start: not-run line can print in its own output, and the 12-hour window, future records and line order are unpinned

- What changed: status.py start: not-run line can print in its own output, and the 12-hour window, future records and line order are unpinned (2 points).
- Criteria passed:
  - AC1: `status.py start` never prints the not-run line in its own output, whether or not its record could be written. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_status_start.py::StartSessionRecordTests`
  - AC2: Given a root with no sdlc-studio directory, or an unwritable .local, when `status.py start` runs, then its output carries no not-run line Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_status_start.py::StartSessionRecordTests::test_start_output_never_carries_the_not_run_line`
  - AC3: Given no session id, when a record is 12 hours old, future-dated, or the line order is read, then the window, the future bound and the order after the ladder's step are each asserted Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_status_start.py::StartSessionRecordTests::test_window_boundary_future_record_and_line_order`
- Risk class: standard (the unit's committed file records no class).
- Independent review: qa-seat-BG2068-claude (qa) APPROVE (2026-12-17).
- Known issues:
  - BG2068 (Low): status.py start: not-run line can print in its own output, and the 12-hour window, future records and line order are unpinned - deferred, ruled by Claude for Darren Benson (operator), under D0732 and D0733.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0733, on 2026-12-17 over fingerprint 8745c9bb88f3bc94.
- Report: RPT0066.

### BG2069: Agent-instructions template sits at 4997 of its 5000 characters, and help/init.md still lists the old separate onboarding steps instead of start

- What changed: Agent-instructions template sits at 4997 of its 5000 characters, and help/init.md still lists the old separate onboarding steps instead of start (1 point).
- Criteria passed:
  - AC1: The agent-instructions template leaves headroom under its cap, and help/init.md onboarding names the same start step the template does. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_agent_instructions_budget.py::BudgetTests`
  - AC2: Given the template, when its characters are counted, then it is at most 4,900 against the 5,000 cap Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_agent_instructions_budget.py::BudgetTests::test_the_template_keeps_headroom`
  - AC3: Given help/init.md, when the onboarding steps are read, then they name `/sdlc-studio start` Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_agent_instructions_budget.py::BudgetTests::test_init_onboarding_names_start`
- Risk class: standard (the unit's committed file records no class).
- Independent review: qa-seat-BG2069-claude (qa) APPROVE (2026-12-17).
- Known issues:
  - BG2069 (Low): Agent-instructions template sits at 4997 of its 5000 characters, and help/init.md still lists the old separate onboarding steps instead of start - deferred, ruled by Claude for Darren Benson (operator), under D0732 and D0733.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0733, on 2026-12-17 over fingerprint 8745c9bb88f3bc94.
- Report: RPT0066.

### BG2070: US1458 brief tests: 400-char goal-cut mutant survives, the 200-char boundary is unpinned, a truncated blast note passes AC2, and the changelog says 'lane brief' for both

- What changed: US1458 brief tests: 400-char goal-cut mutant survives, the 200-char boundary is unpinned, a truncated blast note passes AC2, and the changelog says 'lane brief' for both (1 point).
- Criteria passed:
  - AC1: Each mutant a US1458 test docstring claims to catch fails that test, and the goal cut is pinned at exactly 200 characters. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_lane_builder_brief.py::GoalLineTests`
  - AC2: Given goals of 200 and 201 characters, when a brief opens, then the 200 is whole and the 201 ends in '...' at 200 Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_lane_builder_brief.py::GoalLineTests::test_the_cut_is_exactly_200_characters`
  - AC3: Given a goal cut at 400, when the byte-ceiling test runs, then it fails Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_lane_builder_brief.py::GoalLineTests::test_a_400_cut_breaks_the_byte_ceiling`
  - AC4: Given a brief whose blast note is truncated, when AC2 runs, then it fails Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_lane_builder_brief.py::GoalLineTests::test_a_truncated_blast_note_fails_ac2`
- Risk class: standard (the unit's committed file records no class).
- Independent review: qa-seat-BG2070-claude (qa) APPROVE (2026-12-17).
- Known issues:
  - BG2070 (Low): US1458 brief tests: 400-char goal-cut mutant survives, the 200-char boundary is unpinned, a truncated blast note passes AC2, and the changelog says 'lane brief' for both - deferred, ruled by Claude for Darren Benson (operator), under D0732 and D0733.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0733, on 2026-12-17 over fingerprint 8745c9bb88f3bc94.
- Report: RPT0066.

### BG2071: US1462 cost wording and tests: unpriced-as-$0 mutant survives, role table has no dollars column, reference-retro and sprint-report template still say 'priced cost'

- What changed: US1462 cost wording and tests: unpriced-as-$0 mutant survives, role table has no dollars column, reference-retro and sprint-report template still say 'priced cost' (3 points).
- Criteria passed:
  - AC1: A role's cost is stated in dollars from priced models only, never counting an unpriced model as $0, and the docs describe the cost as dollars. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_cost_anatomy_roles_by_model.py::RoleDollarsTests`
  - AC2: Given a role whose only model is unpriced, when the anatomy is built, then usd is None and the model is named as left out Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_cost_anatomy_roles_by_model.py::RoleDollarsTests::test_an_unpriced_role_is_none_not_zero`
  - AC3: Given the role table, when printed, then each role row carries its dollars Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_cost_anatomy_roles_by_model.py::RoleDollarsTests::test_role_table_has_a_dollars_column`
  - AC4: Given reference-retro.md and the sprint-report template, when read, then neither calls the cost a 'priced cost' in tokens Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_cost_anatomy_roles_by_model.py::RoleDollarsTests::test_docs_state_the_cost_in_dollars`
- Risk class: standard (the unit's committed file records no class).
- Independent review: qa-seat-BG2071-claude (qa) APPROVE (2026-12-17).
- Known issues:
  - BG2071 (Low): US1462 cost wording and tests: unpriced-as-$0 mutant survives, role table has no dollars column, reference-retro and sprint-report template still say 'priced cost' - deferred, ruled by Claude for Darren Benson (operator), under D0732 and D0733.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0733, on 2026-12-17 over fingerprint 8745c9bb88f3bc94.
- Report: RPT0066.

### BG2072: lane land question gate: empty Widen Affects, the home-lane isolated check, parenthetical paths and bulleted fields are unpinned or misread

- What changed: lane land question gate: empty Widen Affects, the home-lane isolated check, parenthetical paths and bulleted fields are unpinned or misread (2 points).
- Criteria passed:
  - AC1: A question file's Sibling, Widen Affects and Answered-by fields are read the same however a builder formats them, and every refusal and answer path is pinned. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_lane_land_question.py::LaneLandQuestionTests`
  - AC2: Given a question with an empty `Widen Affects:`, when land runs, then it refuses naming that the question names none Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_lane_land_question.py::LaneLandQuestionTests::test_an_empty_widen_affects_refuses`
  - AC3: Given a path with a parenthetical note or a bulleted field line, when land runs after a full widening, then the question is answered Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_lane_land_question.py::LaneLandQuestionTests::test_decorated_fields_and_paths_are_read`
  - AC4: Given an Answered-by bug, when land runs, then the question file is kept under landed/ Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_lane_land_question.py::LaneLandQuestionTests::test_answered_by_keeps_the_question_file`
- Risk class: standard (the unit's committed file records no class).
- Independent review: qa-seat-BG2072-claude (qa) APPROVE (2026-12-17).
- Known issues:
  - BG2072 (Low): lane land question gate: empty Widen Affects, the home-lane isolated check, parenthetical paths and bulleted fields are unpinned or misread - deferred, ruled by Claude for Darren Benson (operator), under D0732 and D0733.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0733, on 2026-12-17 over fingerprint 8745c9bb88f3bc94.
- Report: RPT0066.

### BG2073: US1398 dollar ceiling: resize carry-over, spend early return and re-plan raise fallback untested, and the refusal prints unbounded as '$0.00'

- What changed: US1398 dollar ceiling: resize carry-over, spend early return and re-plan raise fallback untested, and the refusal prints unbounded as '$0.00' (2 points).
- Criteria passed:
  - AC1: A dollar ceiling is kept, judged and refused on the same way across resize and re-plan, and a refusal names an unbounded ceiling as unbounded. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_loop_guard_spend_usd.py::ReplanTests`
  - AC2: Given a re-plan that lifts a dollar ceiling to 0, when it is refused, then the message says 'unbounded', not '$0.00' Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_loop_guard_spend_usd.py::ReplanTests::test_refusal_names_unbounded`
  - AC3: Given a resize, when it completes, then `spend_usd` is carried; given a run declaring tokens, then `_usd_declared` is False Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_loop_guard_spend_usd.py::ReplanTests::test_resize_carries_and_tokens_decide`
  - AC4: Given a run with no stamped dollar ceiling, when a re-plan is checked, then the config ceiling is the before-value Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_loop_guard_spend_usd.py::ReplanTests::test_config_ceiling_is_the_before_value`
- Risk class: standard (the unit's committed file records no class).
- Independent review: qa-seat-BG2073-claude (qa) APPROVE (2026-12-17).
- Known issues:
  - BG2073 (Low): US1398 dollar ceiling: resize carry-over, spend early return and re-plan raise fallback untested, and the refusal prints unbounded as '$0.00' - deferred, ruled by Claude for Darren Benson (operator), under D0732 and D0733.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0733, on 2026-12-17 over fingerprint 8745c9bb88f3bc94.
- Report: RPT0066.

### BG2074: US1397 leftovers: US1095 AC1/AC2/AC4 still describe tokens, `cost.baseline_per_point` is a dead key, `run_dollars`' delegated branch is untested

- What changed: US1397 leftovers: US1095 AC1/AC2/AC4 still describe tokens, `cost.baseline_per_point` is a dead key, `run_dollars`' delegated branch is untested (3 points).
- Criteria passed:
  - AC1: The cost docs, config and story criteria state the baseline in dollars the close reads, and no key or function remains for a baseline nothing reads. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_close_cost_regression.py::DollarDocsTests`
  - AC2: Given US1095 AC1, AC2 and AC4, when read, then each states dollars per point as its test asserts Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_close_cost_regression.py::DollarDocsTests::test_us1095_criteria_state_dollars`
  - AC3: Given reference-config.md and config-defaults.yaml, when read, then neither names `cost.baseline_per_point` as standing in for the close Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_close_cost_regression.py::DollarDocsTests::test_the_docs_and_config_state_the_dollar_baseline`
  - AC4: Given a run with delegated lane runs, when `run_dollars` prices it, then the delegated dollars are folded in Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_close_cost_regression.py::DollarDocsTests::test_run_dollars_folds_in_delegated_lane_runs`
- Risk class: standard (the unit's committed file records no class).
- Independent review: qa-seat-BG2074-claude (qa) APPROVE (2026-12-17).
- Known issues:
  - BG2074 (Low): US1397 leftovers: US1095 AC1/AC2/AC4 still describe tokens, `cost.baseline_per_point` is a dead key, `run_dollars`' delegated branch is untested - deferred, ruled by Claude for Darren Benson (operator), under D0732 and D0733.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0733, on 2026-12-17 over fingerprint 8745c9bb88f3bc94.
- Report: RPT0066.

### BG2075: US1399 trend basis: revalidate's `trend_basis_rule` line, `page_cost_marks`' value check and the annex's `yield_basis` row are unpinned or wrong

- What changed: US1399 trend basis: revalidate's `trend_basis_rule` line, `page_cost_marks`' value check and the annex's `yield_basis` row are unpinned or wrong (2 points).
- Criteria passed:
  - AC1: The annex states the `yield_basis` cell exactly as the page writes it, and every mutant the trend-basis tests name is caught. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_report_trend_basis.py::TrendBasisTests`
  - AC2: Given a signed page filed with and without the `trend_basis` mark, when revalidate runs, then each revalidates and removing the rule line fails Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_report_trend_basis.py::TrendBasisTests::test_revalidate_reads_the_trend_basis_mark`
  - AC3: Given a mark at a value other than its stated one, when the trend is built, then it is not counted Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_report_trend_basis.py::TrendBasisTests::test_a_wrong_valued_mark_is_not_counted`
  - AC4: Given the annex row, when read, then it says an unrecorded basis wins on the first row and gives the full cell text Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_report_trend_basis.py::TrendBasisTests::test_the_annex_states_the_cell_as_written`
- Risk class: standard (the unit's committed file records no class).
- Independent review: qa-seat-BG2075-claude (qa) APPROVE (2026-12-17).
- Known issues:
  - BG2075 (Low): US1399 trend basis: revalidate's `trend_basis_rule` line, `page_cost_marks`' value check and the annex's `yield_basis` row are unpinned or wrong - deferred, ruled by Claude for Darren Benson (operator), under D0732 and D0733.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0733, on 2026-12-17 over fingerprint 8745c9bb88f3bc94.
- Report: RPT0066.

### BG2076: A landed lane still reads as in flight in the lane brief and the dashboard, and cost --anatomy puts every lane agent under other

- What changed: A landed lane still reads as in flight in the lane brief and the dashboard, and cost --anatomy puts every lane agent under other (2 points).
- Criteria passed:
  - AC1: A unit landed by `lane land` is never named as in flight or unreturned, and a lane agent's cost is counted under the role it was briefed for. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_lane_land_in_flight.py::LandedLaneTests`
  - AC2: Given a unit landed by `sprint lane land` without a `lane return`, when `sprint lane brief` runs for another unit, then it does not name the landed unit as in flight or never returned Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_lane_land_in_flight.py::LandedLaneTests::test_a_landed_unit_is_not_in_flight`
- Risk class: standard (the unit's committed file records no class).
- Independent review: qa-seat-BG2076-claude (qa) APPROVE (2026-12-17).
- Known issues:
  - BG2076 (Low): A landed lane still reads as in flight in the lane brief and the dashboard, and cost --anatomy puts every lane agent under other - deferred, ruled by Claude for Darren Benson (operator), under D0732 and D0733.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0733, on 2026-12-17 over fingerprint 8745c9bb88f3bc94.
- Report: RPT0066.

### BG2090: The blast radius note in lane and review briefs reads a repo map nothing refreshes and never states its age

- What changed: The blast radius note in lane and review briefs reads a repo map nothing refreshes and never states its age (3 points).
- Criteria passed:
  - AC1: A blast radius note never presents a caller set read from a map older than the tree it describes without saying so. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_repo_map_blast.py`
  - AC2: The behaviour described is corrected: The Blast radius section of the lane brief and of every review brief is built from sdlc-studio/.local/repo-map.json, which only a hand-run `repo_map.py build`... Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_repo_map_blast.py::StaleMapTests`
  - AC3: Following the recorded steps no longer reproduces the defect: Build the map in a scratch project, commit a new module importing a unit's Affects file, then run `repo_map.py blast --unit <id>`: the new caller is missing... Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_repo_map_blast.py::StaleMapTests`
  - AC4: The proposed fix lands, pinned by a test: Stamp the note with the map's `generated_at` and commit, and when the map predates the newest commit touching the unit's Affects or their importers, say the... Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_repo_map_blast.py::StaleMapTests`
- Risk class: standard (the unit's committed file records no class).
- Independent review: eng-seat-BG2090-claude (engineering) APPROVE (2026-12-17).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0733, on 2026-12-17 over fingerprint 5ba6cbb42fcaf7fd.
- Report: RPT0067.

### BG2091: The PRD and five help pages lag the v6.7 delta

- What changed: The PRD and five help pages lag the v6.7 delta (3 points).
- Criteria passed: none ticked.
- Criteria not ticked: AC1, AC2, AC3, AC4.
- Risk class: standard (the unit's committed file records no class).
- Independent review: qa-seat-BG2091-claude (qa) APPROVE (2026-12-17).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0733, on 2026-12-17 over fingerprint 5ba6cbb42fcaf7fd.
- Report: RPT0067.

### BG2092: The TRD and TSD lag the v6.7 delta: a shipped dollar ceiling is listed as not built

- What changed: The TRD and TSD lag the v6.7 delta: a shipped dollar ceiling is listed as not built (3 points).
- Criteria passed: none ticked.
- Criteria not ticked: AC1, AC2, AC3, AC4.
- Risk class: standard (the unit's committed file records no class).
- Independent review: qa-seat-BG2092-claude (qa) APPROVE (2026-12-17).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0733, on 2026-12-17 over fingerprint 5ba6cbb42fcaf7fd.
- Report: RPT0067.

### BG2093: The seat cards contradict the story gap route, and no persona card has ever been reviewed

- What changed: The seat cards contradict the story gap route, and no persona card has ever been reviewed (2 points).
- Criteria passed: none ticked.
- Criteria not ticked: AC1, AC2, AC3, AC4.
- Risk class: standard (the unit's committed file records no class).
- Independent review: qa-seat-BG2093-claude (qa) APPROVE (2026-12-17).
- Known issues: none recorded.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0733, on 2026-12-17 over fingerprint 5ba6cbb42fcaf7fd.
- Report: RPT0067.

### US1465: Cut v6.7.0

- What changed: Cut v6.7.0 (3 points).
- Criteria passed:
  - AC1: Given the tree after runs 1 to 4 of v6.7 are signed on main, when the version homes are bumped and `release_cut.py changelog-cut --version 6.7.0` runs, then `check_versions.py --strict` exits 0; package.json, package-lock.json and `sdlc-studio/.version` read 6.7.0; the CHANGELOG holds a `## [6.7.0] - <date>` section composed from every pending `changelog.d/` fragment (the Breaking fragment BG2074-breaking included), `[Unreleased]` is empty, no fragment is left in changelog.d/, and `sdlc-studio/reports/releases.jsonl` records 6.7.0 with the signed reports since 6.6.3 Verify: `shell python3 tools/check_versions.py --strict && python3 -m pytest -q tools/tests/test_lean_release_cut_v670.py::ReleaseCutTests::test_every_version_home_and_the_section_name_670`
  - AC2: Given README, docs/INSTALL.md, docs/enterprise.md, docs/existing-users.md and docs/known-issues.md, when the cut is committed, then every install and version example pins v6.7.0; README links docs/release-notes-v6.7.0.md and calls 6.7.0, and only 6.7.0, the current release; the notes lead with what the release changes for an upgrading project, carry an `## Upgrading from 6.6.3` section that states each Breaking change and each new or retired config key, and claim nothing the code does not do; docs/existing-users.md gains From 6.6.3 to 6.7.0; and docs/known-issues.md is regenerated by `known_issues.py write --release 6.7.0` with no open finding above Low, so `known_issues.py check` and `bar` pass Verify: `shell python3 tools/known_issues.py check && python3 tools/known_issues.py bar && python3 -m pytest -q tools/tests/test_lean_release_cut_v670.py::ReleaseCutTests::test_the_notes_and_pins_name_670`
  - AC3: Given the three specifications, when the cut is committed, then each Version field reads 6.7.0, its Coverage line or baseline reads v6.7.0 as cut, and each carries a release-cut revision or Changelog row naming this story Verify: `pytest tools/tests/test_lean_release_cut_v670.py::ReleaseCutTests::test_the_specs_read_670`
- Risk class: standard (the unit's committed file records no class).
- Independent review: qa-seat-US1465-claude (qa) APPROVE (2026-12-17).
- Known issues:
  - cost (close gap): RETRO0182: $2.29 per gate-cleared point ($6.86 over 3 point(s)) is 2.08 x the baseline $1.10 per point, the median of the dollars per point of the 5 most recent earlier signed run(s) whose pages state one (RUN-01M9WXY2, RUN-01M9Y2N9, RUN-01M9ZQN0, RUN-01MA245S, RUN-01MA0PHX), over 1.5 x. Per unit (priced input-equivalent tokens, priced span): US1465 1,165,646; unattributed remainder 880,441. The retro names the cause under `## Cost`.
- Accountable: Darren Benson, whose signature on its report was entered under delegation, authorised by decision D0733, on 2026-12-17 over fingerprint 1622f5e4052e2409.
- Report: RPT0068.

## Known issues not tied to one change

The reports' known issues whose id and detail name none of the changes above.

- CR0791 (Medium): Prevent or retire lesson LC-033 (a bug groomed for a lane names its fragment) - deferred, ruled by Claude for Darren Benson (operator), under D0732 and D0733.
- cache-read (close gap): RETRO0178: other's cache-read share 35.9% is 18.5 points below its mean 54.4% over 5 signed page(s) (RPT0059, RPT0060, RPT0061, RPT0062, RPT0063), more than 10. The retro names other under `## Cost`.
- retro-validate (close gap): - missing cache-read cause - the close recorded other's cache-read share 35.9%, -18.5 points against its mean 54.4% over 5 signed page(s), more than 10 down: add a `## Cost` bullet naming other that says why.
- gate (close gap): retro: batch retro RETRO0178 incomplete - missing cache-read cause - the close recorded other's cache-read share 35.9%, -18.5 points against its mean 54.4% over 5 signed page(s), more than 10 down: add a `## Cost` bullet naming other that says why.
- BG2049 (Low): BG1989 did not converge in review: round 2 REJECT findings - deferred, ruled by Claude for Darren Benson (operator), under D0732 and D0733.
- BG2057 (Low): BG2000 did not converge in review: round 2 REJECT findings - deferred, ruled by Claude for Darren Benson (operator), under D0732 and D0733.
- review-coverage (close gap): 2 unit(s) in this batch are covered by NO independent review: BG1989, BG2000.
- checklist (close gap): known-issues: 2 batch unit(s) the run cannot end over: BG1989 (Open) - unanswered delivery REJECT - findings NONE filed; BG2000 (Open) - unanswered delivery REJECT - findings NONE filed.
- unpriced (close gap): BG1989: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1989 --agent A`.
- unpriced (close gap): BG2000: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG2000 --agent A`.
- report-hold:terminal-gate (close gap): 2 batch unit(s) whose terminal gate is UNMET - BG1989: BG1989 -> Fixed blocked (1 requirement(s), all listed): BG1989 carries an unanswered delivery REJECT (qa-seat-BG1989-claude (qa)'s REJECT of 2026-12-16; qa-seat-BG1989-claude (qa)'s REJECT of 2026-12-16): 8 finding(s) outstanding - the recorded shape still excuses a key when the quote's nested list item opens its fence on a continuation line: `- # h\n  > - x\n  >   ```\n>   ~~~\n> Verified: yes\n> ~~~\n` and the smaller `- a\n  > - x\n  >   ```\n>   ```\n> Verified: yes\n` read the key as code in markdown-it commonmark, but `_fenced_lines` reads prose and `_excused` returns True at head. The item line `> - x` (whitespace-padded) has more quote markers than the outer item, so `nested` is False, `outer` is emptied and `list_column` overwritten (gate.py:1639-1640), the fence's `block_in` lacks the outer item, and the unindented `>` line stays inside the fence. The same holds for an HTML comment (`- a\n  > - x\n  >   <!--\n>   ```\n> Verified: yes\n`) and for `- a\n  > - x\n>   ```\n> Verified: yes\n`. The fix covers only the opener on the item's own line or in a quote with no list of its own, and no test has a list item inside the quote with the opener on a later line. The base reads these the same way, so this diff did not cause it; it is tagged new under the brief's reach rule, as an uncovered path of this unit's own defect; counting a tab after a list marker by columns makes `-\t# h\n  - \n    Verified: yes\n` and `-\ta\n  - \n    Verified: yes\n` read the last line as code, where the base and markdown-it read prose (gate.py:1641-1642). It fails closed (a genuine close is refused, never excused) and the space-indented spelling `-   # h` already over-reads at the base because an empty list item is not recognised, so it is not held; the changelog sentence "A fence or HTML comment opened in such a quote now ends with the list item" is false when the quote holds a list of its own (changelog.d/BG1989.md:3); AC1's alternative record is absent: the bug file holds neither the rebuilt shape nor the variants tried (BG1989 bug file, Acceptance Criteria) .... A REJECT has two exits: a round-2 APPROVE from the reviewer who rejected, or carrying the unit at the review cap: that reviewer's round-2 REJECT, recorded in the open run, files the findings as a bug and drops the unit from the batch, so the run closes without it. A carried unit is still refused Done: it is delivered again in a later run and reaches Done on an APPROVE from the reviewer who rejected it (the same reviewer id), which the review cap admits however many rounds that run recorded. A ruling in a retro's `Known issues carried` table does not discharge it, and a `--force` waiver is recorded in the artefact's `Forced-override` field. Override with --force.; BG2000: BG2000 -> Fixed blocked (1 requirement(s), all listed): BG2000 carries an unanswered delivery REJECT (qa-seat-BG2000-claude (qa)'s REJECT of 2026-12-16; qa-seat-BG2000-claude (qa)'s REJECT of 2026-12-16): 7 finding(s) outstanding - the new paragraph-continuation rule excuses a key CommonMark reads as code once the reader has already misplaced its containers: `1. a\n   2. ## h\n  x\n2. ## h\n         Verified: x` (and the `)` form) is excused at HEAD and refused at the base ref, while markdown-it and micromark both read line 5 as an indented code block in the second item. The reader takes the nested `2. ## h` as an item, because the item's own first line `1. a` never sets `prose` (the `not number_of` guard at gate.py:1739 tests the marker line, not its content), so the heading lets the col-2 `x` close every list, and the col-0 `2. ## h` then satisfies `continues` (gate.py:1668-1671) as paragraph text and opens no item. At the base the `_NUMBERED_ITEM` shape was only an indent-test waiver and the item opened. A differential fuzz (head vs base vs CommonMark, 120k shapes) found this family as the only fail-open change, a second instance being (opening with four spaces) `- b\n3. b\n   2) ## h\ntext\n2) ## h\n        Verified: x`. It contradicts the fragment's own claim that where the reader cannot tell it still reads the line as code (changelog.d/BG2000.md:5); the `in_paragraph` guard of `continues` is unpinned: dropping it (gate.py:1670) passes FencedLinesContainerTests and CloseOwned tests, yet makes (opening with three spaces) `2) ## h\n     Verified: x` at document start excused where CommonMark reads code, so a later edit can drop it green; the sibling filter `outer = [c for c in outer if c <= columns]` (gate.py:1712) is unpinned: replacing it with a no-op survives, yet excuses (opening with two spaces) `x\n  - b\n    - b\n   - ~~~\n    Verified: x` (CommonMark: code); the docstring (gate.py:1569-1571) says a non-1 item continues when the line above is paragraph text starting with a letter or digit in the same item, but a list item's own first line (`1) a`) is never counted as that text, so `1) a\n   2) ## h` still opens a nested list, against CommonMark .... A REJECT has two exits: a round-2 APPROVE from the reviewer who rejected, or carrying the unit at the review cap: that reviewer's round-2 REJECT, recorded in the open run, files the findings as a bug and drops the unit from the batch, so the run closes without it. A carried unit is still refused Done: it is delivered again in a later run and reaches Done on an APPROVE from the reviewer who rejected it (the same reviewer id), which the review cap admits however many rounds that run recorded. A ruling in a retro's `Known issues carried` table does not discharge it, and a `--force` waiver is recorded in the artefact's `Forced-override` field. Override with --force.
- report-hold:unanswered-review (close gap): 2 batch unit(s) whose review is unanswered - BG1989: Open - unanswered delivery REJECT; BG2000: Open - unanswered delivery REJECT.
- BG2080 (Low): BG2049 did not converge in review: round 2 REJECT findings - not-stop-ship, ruled by Claude (orchestrator).
- BG2081 (Low): BG2057 did not converge in review: round 2 REJECT findings - not-stop-ship, ruled by Claude (orchestrator).
- BG2082 (Low): The close's carve-out reader is a hand-rolled CommonMark reader that does not converge: a fuzz still finds fail-open shapes - not-stop-ship, ruled by Claude (orchestrator).
- BG2083 (Low): A hand batch drop of a unit carried at the review cap lets transition set Fixed move it without the carry reason - not-stop-ship, ruled by Claude (orchestrator).
- BG2084 (Low): lane run and lane return misread a unit's landing state - not-stop-ship, ruled by Claude (orchestrator).
- BG2085 (Low): lane run cannot run a repair: it renders only the first-build brief, so repair cost is unmeasured - not-stop-ship, ruled by Claude (orchestrator).
- BG2086 (Low): The carry and rejoinder paperwork trips its own refusals - not-stop-ship, ruled by Claude (orchestrator).
- BG2087 (Low): A retired config key or a new test module reaches only the push gate before its coupled edits are checked - not-stop-ship, ruled by Claude (orchestrator).
- BG2088 (Low): Three shipped pages over-claim: status INTEGRITY section, upgrade exceptions, report dollars - not-stop-ship, ruled by Claude (orchestrator).
- BG2089 (Low): `release_cut.py` calls a signed 6.6.3 evidence pack stale and tells the operator to rebuild it - not-stop-ship, ruled by Claude (orchestrator).
- BG2094 (Low): Dollar cost reporting mixes cost bases, hides a partly priced role and offers no on-record raise of a dollar ceiling - not-stop-ship, ruled by Claude (orchestrator).
- BG2095 (Low): Answered-by releases a lane question on any bug id, the unit's own included - not-stop-ship, ruled by Claude (orchestrator).
- BG2096 (Low): Three constants are copied across files with only a comment to keep them in step - not-stop-ship, ruled by Claude (orchestrator).
- BG2097 (Low): reference-reconcile.md says status reads reconcile-state.json and prints a reconcile line, but no script reads that file - not-stop-ship, ruled by Claude (orchestrator).
- BG1989 (carried unit): planned and not delivered by this run.
- BG2000 (carried unit): planned and not delivered by this run.
- cache-read (close gap): RETRO0181: other's cache-read share 31.0% is 15.4 points below its mean 46.4% over 5 signed page(s) (RPT0061, RPT0062, RPT0063, RPT0064, RPT0065), more than 10. The retro names other under `## Cost`.
- BG2098 (Low): Re-closing a report moves its row to the end of the reports index, out of id order - not-stop-ship, ruled by Claude (orchestrator).

## Accountability

Each change names the principal recorded on its report's signature, with the signing date and the fingerprint signed. The signature is the one the run's committed record holds, and the report's figures re-derive that fingerprint; a report they no longer re-derive, or whose own signature the run record does not hold, refuses the pack. A signature entered under delegation says so and names the decision that authorised it. No record names an accountable person per unit, so every change of a report names that report's signer; a blank principal, one that reads as an agent or one the review ledgers record as an author of that report's own units refuses the pack.
