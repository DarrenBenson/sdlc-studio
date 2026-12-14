# Evidence pack: release 6.6.2

Built by `release_cut.py evidence-pack` from the records committed at `b932a3dc61db`, over the signed reports RPT0055, RPT0056, RPT0057, RPT0058, RPT0059, RPT0060. Uncommitted edits and the tool's local state are not read.

Passed criteria are each unit's ticked criteria and their Verify lines, as its committed file holds them. A verify run is recorded only in local state, which is not a committed record, so this pack does not read one.

An independent review is the latest verdict of each reviewing seat whose reviewer is not the unit's recorded author, never a self-review or a unit closed before the review gate.

## Changes

### BG1799: The weekly corpus-verify run reads US0031 AC3 and US0284 AC4 red because `test_gate.py`'s GateRealWrapperTests took 554 s in the batch, past the 450 s per-verifier ceiling

- What changed: The weekly corpus-verify run reads US0031 AC3 and US0284 AC4 red because `test_gate.py`'s GateRealWrapperTests took 554 s in the batch, past the 450 s per-verifier ceiling (2 points).
- Criteria passed:
  - AC1: The class's real gate run does not see the runner's boundary switch: with Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_gate.py::GateRealWrapperTests::test_the_real_run_does_not_inherit_the_boundary_switch`
  - AC2: With the boundary switch set, the class runs well inside verify's default Verify: `shell SDLC_STUDIO_BOUNDARY_SUITE=1 timeout 120 python3 -m pytest -q -p no:cacheprovider .claude/skills/sdlc-studio/scripts/tests/test_gate.py::GateRealWrapperTests`
- Criteria not ticked: AC3.
- Independent review: qa-seat-BG1799-aea91735d4fe4dc42 (qa) APPROVE (2026-12-10).
- Known issues:
  - unpriced (close gap): BG1799: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1799 --agent A`.
- Accountable: Darren Benson, who signed its report on 2026-12-10 over fingerprint c55a3665c088324e.
- Report: RPT0055.

### BG1872: the report twin's dunder wrap still puts backticks inside a typed mailto or ftp autolink

- What changed: the report twin's dunder wrap still puts backticks inside a typed mailto or ftp autolink (1 point).
- Criteria passed:
  - AC1: A dunder inside a typed autolink of any URI scheme is left as it is in the Markdown twin Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_sprint_report_md_dunder.py::AnyAutolinkSchemeTests`
- Independent review: qa-seat-BG1872-ab1f00167c60eb596 (qa) APPROVE (2026-12-10).
- Known issues:
  - unpriced (close gap): BG1872: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1872 --agent A`.
- Accountable: Darren Benson, who signed its report on 2026-12-10 over fingerprint c55a3665c088324e.
- Report: RPT0055.

### BG1873: `test_scripts_executable.py` sweeps every shipped script but names one arbitrary census subject and carries no sweep marker

- What changed: `test_scripts_executable.py` sweeps every shipped script but names one arbitrary census subject and carries no sweep marker (1 point).
- Criteria passed:
  - AC1: The executable-bit sweep carries a sweep marker the gate's selection reads, and no arbitrary census subject Verify: `grep '^# test-selection: sweep' .claude/skills/sdlc-studio/scripts/tests/test_scripts_executable.py`
- Independent review: qa-seat-BG1873-a1793ae00956f0368 (qa) APPROVE (2026-12-10).
- Known issues:
  - unpriced (close gap): BG1873: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1873 --agent A`.
- Accountable: Darren Benson, who signed its report on 2026-12-10 over fingerprint c55a3665c088324e.
- Report: RPT0055.

### BG1874: tsd.md names two test-module naming conventions when most modules follow a third

- What changed: tsd.md names two test-module naming conventions when most modules follow a third (1 point).
- Criteria passed:
  - AC1: tsd.md names the per-behaviour module convention beside the per-script and per-unit lean ones Verify: `grep 'per-behaviour' sdlc-studio/tsd.md`
- Independent review: qa-seat-BG1874-a1c2537449ac17b48 (qa) APPROVE (2026-12-10).
- Known issues:
  - unpriced (close gap): BG1874: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1874 --agent A`.
- Accountable: Darren Benson, who signed its report on 2026-12-10 over fingerprint c55a3665c088324e.
- Report: RPT0055.

### BG1875: `file_finding.py` says artifact.py imports its v3 preview constants, but artifact.py keeps its own copies

- What changed: `file_finding.py` says artifact.py imports its v3 preview constants, but artifact.py keeps its own copies (1 point).
- Criteria passed:
  - AC1: artifact.py's preview id and one-id note are `file_finding`'s own objects, as the comment says Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_artifact.py::V3PreviewConstantsSourceTests`
- Independent review: qa-seat-BG1875-ae16a311e5143998a (qa) APPROVE (2026-12-10).
- Known issues:
  - unpriced (close gap): BG1875: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1875 --agent A`.
- Accountable: Darren Benson, who signed its report on 2026-12-10 over fingerprint c55a3665c088324e.
- Report: RPT0055.

### BG1876: fourteen stories describe Abena Osei as running the skill's sprints, where her card says she reads the record and signs the runs

- What changed: fourteen stories describe Abena Osei as running the skill's sprints, where her card says she reads the record and signs the runs (1 point).
- Criteria passed:
  - AC1: No story describes Abena Osei as running the skill's sprints Verify: `shell ! grep -l "runs the skill's sprints" sdlc-studio/stories/*.md`
- Independent review: qa-seat-BG1876-a2ae0164c95dd3ed3 (qa) APPROVE (2026-12-10).
- Known issues:
  - unpriced (close gap): BG1876: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1876 --agent A`.
- Accountable: Darren Benson, who signed its report on 2026-12-10 over fingerprint c55a3665c088324e.
- Report: RPT0055.

### BG1877: the evidence pack's malformed-report refusal names the report and the raw exception text, not the field by name

- What changed: the evidence pack's malformed-report refusal names the report and the raw exception text, not the field by name (2 points).
- Criteria passed:
  - AC1: A malformed field in a committed report's signature block is refused naming the report and the field by its name Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_evidence_pack_build.py::MalformedReportRefusalTests`
- Independent review: qa-seat-BG1877-a190cfc1054a1972b (qa) APPROVE (2026-12-10).
- Known issues:
  - unpriced (close gap): BG1877: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1877 --agent A`.
- Accountable: Darren Benson, who signed its report on 2026-12-10 over fingerprint c55a3665c088324e.
- Report: RPT0055.

### BG0946: reports/_index.md Last Updated is not restamped when a report is filed

- What changed: reports/_index.md Last Updated is not restamped when a report is filed (2 points).
- Criteria passed:
  - AC1: Filing a report into an index that already exists restamps `reports/_index.md` `Last Updated` to that report's generated date, not only when the index is first created (`sprint_report._sync_report_index`) Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_sprint_report.py -k restamps_report_index`
  - AC2: `reconcile detect` reports `stale-index-stamp` for a report index whose `Last Updated` is older than its newest `Generated` row, and `reconcile apply` clears it Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_reconcile.py -k report_index_stale_stamp`
- Independent review: qa-seat-BG0946-a06bee0e7ed7c888f (qa) APPROVE (2026-12-10).
- Known issues:
  - unpriced (close gap): BG0946: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG0946 --agent A`.
- Accountable: Darren Benson, who signed its report on 2026-12-10 over fingerprint 00131335af34666a.
- Report: RPT0056.

### BG0953: Full-template story and TSD ship unrendered {{config.story_quality.*}} placeholders

- What changed: Full-template story and TSD ship unrendered {{config.story_quality.*}} placeholders (1 point).
- Criteria passed:
  - AC1: A story written by `artifact.py new --type story --template full` contains no `{{config.` token and no `Minimum edge cases` or `Minimum test scenarios` line Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_artifact.py::FullTemplateTests::test_a_full_story_carries_no_config_token_or_floor_line`
  - AC2: The same holds for a planning story raised by `artifact.py promote --id <id> --to full` Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_artifact.py::FullTemplateTests::test_a_promoted_story_carries_no_config_token_or_floor_line`
  - AC3: reference-config.md no longer names the story template as a reader of `story_quality.edge_cases.api` or `story_quality.test_scenarios.api` Verify: `shell ! grep -qE '^\| .(edge_cases\.api|test_scenarios\.api). \|.*story template' .claude/skills/sdlc-studio/reference-config.md`
- Independent review: qa-seat-BG0953-a46f02b5e888a988f (qa) APPROVE (2026-12-10).
- Known issues:
  - unpriced (close gap): BG0953: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG0953 --agent A`.
- Accountable: Darren Benson, who signed its report on 2026-12-10 over fingerprint 00131335af34666a.
- Report: RPT0056.

### BG0966: review_prep persona_usage calls a persona unused unless its file's H1 appears verbatim in prd.md - stories, CRs and consult logs are never read

- What changed: review_prep persona_usage calls a persona unused unless its file's H1 appears verbatim in prd.md - stories, CRs and consult logs are never read (2 points).
- Criteria passed:
  - AC1: A persona linked by path from a story is not reported unused Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_review_prep_persona_usage.py -k path_link_counts`
  - AC2: A persona named only by display name in a CR is not reported unused Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_review_prep_persona_usage.py -k display_name_counts`
  - AC3: A persona referenced nowhere is still reported unused Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_review_prep_persona_usage.py -k unreferenced_still_unused`
- Independent review: qa-seat-BG0966-a6633860596332bf1 (qa) APPROVE (2026-12-10).
- Known issues:
  - unpriced (close gap): BG0966: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG0966 --agent A`.
- Accountable: Darren Benson, who signed its report on 2026-12-10 over fingerprint 00131335af34666a.
- Report: RPT0056.

### BG0977: help/status.md documents '/sdlc-studio status --brief' but status.py has no --brief, so the documented one-line summary errors

- What changed: help/status.md documents '/sdlc-studio status --brief' but status.py has no --brief, so the documented one-line summary errors (1 point).
- Criteria passed:
  - AC1: The command help/status.md documents for the one-line summary runs and prints one line Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_status_brief.py -k brief_prints_one_line`
- Independent review: qa-seat-BG0977-a1045c01bb4aca870 (qa) APPROVE (2026-12-10).
- Known issues:
  - unpriced (close gap): BG0977: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG0977 --agent A`.
- Accountable: Darren Benson, who signed its report on 2026-12-10 over fingerprint 00131335af34666a.
- Report: RPT0056.

### BG0984: Changing a criterion's Verify expression keeps the old Verified date and evidence when the new one passes

- What changed: Changing a criterion's Verify expression keeps the old Verified date and evidence when the new one passes (2 points).
- Criteria passed:
  - AC1: After a criterion's Verify expression changes and the new one passes, `verify_ac.py run` rewrites its Verified date to the run's date, and no evidence from the earlier expression's run stays attached to it Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_verify_restamp_on_changed_expression.py -k changed_expression_restamps`
  - AC2: A criterion whose Verify expression is unchanged and still passes keeps its Verified date, so a re-run does not churn every stamp Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_verify_restamp_on_changed_expression.py -k unchanged_expression_keeps_its_stamp`
- Independent review: qa-seat-BG0984-a8120c3644191ce5f (qa) APPROVE (2026-12-10).
- Known issues:
  - unpriced (close gap): BG0984: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG0984 --agent A`.
- Accountable: Darren Benson, who signed its report on 2026-12-10 over fingerprint 00131335af34666a.
- Report: RPT0056.

### BG1008: A waiver recorded before the run can answer a checklist row while the page's Waivers in force section says no gate stood down

- What changed: A waiver recorded before the run can answer a checklist row while the page's Waivers in force section says no gate stood down (2 points).
- Criteria passed:
  - AC1: A page whose checklist row was answered by a waiver dated before the run names that waiver in Waivers in force, and the section never says no gate stood down while a row it lists is WAIVED Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_report_waivers_in_force_used.py::WaiversInForceTests::test_a_waiver_that_answered_a_row_is_listed_whatever_its_date`
- Independent review: qa-seat-BG1008-aa08c4b8b1ee8d09d (qa) APPROVE (2026-12-10).
- Known issues:
  - unpriced (close gap): BG1008: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1008 --agent A`.
- Accountable: Darren Benson, who signed its report on 2026-12-10 over fingerprint 00131335af34666a.
- Report: RPT0056.

### BG1011: LL0056 ships with its label doubled and the template's placeholder sections left in, and nothing refuses a lesson with an unfilled placeholder

- What changed: LL0056 ships with its label doubled and the template's placeholder sections left in, and nothing refuses a lesson with an unfilled placeholder (3 points).
- Criteria passed:
  - AC1: No shipped lesson carries a repeated `**Lesson.**` label or an unfilled `{{...}}` placeholder section Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_lessons_placeholders.py::LessonPlaceholderTests::test_no_shipped_lesson_carries_a_placeholder_or_a_doubled_label`
  - AC2: `lessons.py add --global` writes a lesson with no unfilled `{{...}}` section: an optional section the author did not supply is omitted, not left as a placeholder Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_lessons_placeholders.py::LessonPlaceholderTests::test_add_global_leaves_no_placeholder`
- Independent review: qa-seat-BG1011-a64c2aeb46fe0d50b (qa) APPROVE (2026-12-10).
- Known issues:
  - unpriced (close gap): BG1011: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1011 --agent A`.
- Accountable: Darren Benson, who signed its report on 2026-12-10 over fingerprint 00131335af34666a.
- Report: RPT0056.

### BG1024: verify_ac's grep verb takes a leading flag as the pattern, so `grep -q -e X file` and `grep -E ... file` Verify lines fail

- What changed: verify_ac's grep verb takes a leading flag as the pattern, so `grep -q -e X file` and `grep -E ... file` Verify lines fail (2 points).
- Criteria passed:
  - AC1: Given a Verify line `grep -E 'a|b' <file>` over a file containing `a`, when verify_ac runs it, then the criterion passes, and the same line over a file containing neither `a` nor `b` fails Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_verify_ac_grep_flags.py::GrepFlagTests::test_extended_flag_is_read_as_a_flag`
  - AC2: Given a Verify line `grep -q -e foo <file>` over a file containing `foo`, when verify_ac runs it, then the criterion passes Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_verify_ac_grep_flags.py::GrepFlagTests::test_e_pattern_is_the_pattern`
  - AC3: Given a Verify line `grep -Ran <file>` whose leading token is not a known flag, when verify_ac builds the command, then it still searches for `-Ran` literally Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_verify_ac_grep_flags.py::GrepFlagTests::test_an_unknown_dash_token_stays_the_pattern`
  - AC4: Given a Verify line `grep -q A f && grep -q B g` where A matches `f` and B does not match `g`, when `verify_ac.py run` checks it, then the criterion fails, or the line is refused for carrying a shell operator the grep verb cannot run. Fails on: a pass, because the verb hands `&&`, `grep` and the rest to `rg` as paths and `rg -q` exits 0 on the first match despite the missing paths (found in run twenty-three on BG1551 AC4). Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_verify_ac_grep_flags.py::GrepFlagTests::test_a_chained_grep_is_refused_not_passed_on_its_first_match`
- Independent review: qa-seat-BG1024-ae7850aaf05b67835 (qa) APPROVE (2026-12-10).
- Known issues:
  - unpriced (close gap): BG1024: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1024 --agent A`.
- Accountable: Darren Benson, who signed its report on 2026-12-10 over fingerprint 00131335af34666a.
- Report: RPT0056.

### BG1079: A unit carried at the review cap gets a criterion for every ISSUES item, including info rulings and pre-existing findings already filed

- What changed: A unit carried at the review cap gets a criterion for every ISSUES item, including info rulings and pre-existing findings already filed (1 point).
- Criteria passed:
  - AC1: A REJECT carried at the cap gives the carried bug a criterion for each [new] non-info finding only, and names its [pre-existing] and info items in the summary Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_critic_carry.py -k carried_criteria_skip_info_and_pre_existing`
- Independent review: qa-seat-BG1079-a3f4210aa9927795f (qa) APPROVE (2026-12-10).
- Known issues:
  - unpriced (close gap): BG1079: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1079 --agent A`.
- Accountable: Darren Benson, who signed its report on 2026-12-10 over fingerprint 00131335af34666a.
- Report: RPT0056.

### BG1276: The footprint counter splits Affects on every comma, so a path inside a bracketed note is dropped from the unit's file count

- What changed: The footprint counter splits Affects on every comma, so a path inside a bracketed note is dropped from the unit's file count (2 points).
- Criteria passed:
  - AC1: Given an Affects field `a.py (with b.py, c.py)`, when the footprint is counted, then it reads the field as `declared_keys` does, split on the commas outside the brackets, and no fragment of the note is lost or miscounted. Fails on: the field split on the comma inside the note. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_engagement_floor.py::DeclarationIsCheckableTests::test_a_comma_inside_a_bracketed_note_does_not_split_the_field`
  - AC2: Given the three shapes in this tree (a note holding one comma, a note holding several, and a note followed by further paths), when `_declared_tokens` reads each, then its tokens equal those `sdlc_md.affects_files` returns for the same field. Fails on: the footprint counter and the ownership reader disagreeing on any shape. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_engagement_floor.py::DeclarationIsCheckableTests::test_the_footprint_and_ownership_readers_agree_on_bracketed_notes`
  - AC3: Given an Affects field with no bracketed note, when the footprint is counted, then the count is what it was before. Fails on: a plain comma-separated declaration counted differently. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_engagement_floor.py::DeclarationIsCheckableTests::test_a_plain_declaration_counts_as_before`
- Independent review: qa-seat-BG1276-a333e64b3eed3fe19 (qa) APPROVE (2026-12-10).
- Known issues:
  - unpriced (close gap): BG1276: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1276 --agent A`.
- Accountable: Darren Benson, who signed its report on 2026-12-10 over fingerprint 00131335af34666a.
- Report: RPT0056.

### BG1277: The close's closing-review row does not credit a unit carried at the review cap whose carrying bug was fixed and approved in the same run

- What changed: The close's closing-review row does not credit a unit carried at the review cap whose carrying bug was fixed and approved in the same run (2 points).
- Criteria passed:
  - AC1: Given a unit carried at the review cap whose carrying bug is in the batch and Fixed on an independent APPROVE inside the run, when `sprint.py close --dry-run` prints the closing-review row, then the carried unit is not named as unresolved. Fails on: the row reading only the carried unit's latest REJECT, so a waiver is the only way through. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_sprint_report.py::ClosingReviewVerdictTests::test_a_carried_unit_whose_carrying_bug_was_approved_is_answered`
  - AC2: Given the same run, when the report lists its discharged carries, then the carried unit is among them once it is terminal. Fails on: `_discharged_carry` crediting only an APPROVE on the carried unit itself. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_sprint_report.py::ClosingReviewVerdictTests::test_a_carry_answered_through_its_carrying_bug_is_discharged`
  - AC3: Given a carrying bug that is not terminal, or whose only APPROVE is its author's or falls outside the run, when the closing-review row is printed, then the carried unit is still named as unresolved. Fails on: any carrying bug, whatever its state, clearing the carried unit. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_sprint_report.py::ClosingReviewVerdictTests::test_an_unanswered_carrying_bug_leaves_the_carry_unresolved`
- Independent review: qa-seat-BG1277-a99e431bb1522e5e7 (qa) APPROVE (2026-12-10).
- Known issues:
  - unpriced (close gap): BG1277: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1277 --agent A`.
- Accountable: Darren Benson, who signed its report on 2026-12-10 over fingerprint 00131335af34666a.
- Report: RPT0056.

### BG1283: One old Codex thread whose rollout file is gone makes every later Codex reading in that workspace unmetered, permanently

- What changed: One old Codex thread whose rollout file is gone makes every later Codex reading in that workspace unmetered, permanently (2 points).
- Criteria passed:
  - AC1: Given a Codex store whose workspace holds one live thread and one old thread that spent tokens, whose rollout file has since been removed and which has not changed since the run opened, when the Codex meter reads the workspace, then the reading carries the live thread's tokens and components, not tokens None. Fails on: one pruned rollout making every later reading in the workspace unmetered. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_meter_codex.py::CodexMeterTests::test_an_old_thread_whose_rollout_is_gone_is_skipped_and_the_rest_is_read`
  - AC2: Given that same store, when the meter reads it, then the reading's basis says how many threads were skipped for a missing rollout and names each by its thread id, and its `threads` count leaves them out. Fails on: a thread dropped from the sum with nothing on the page saying so. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_meter_codex.py::CodexMeterTests::test_the_basis_names_each_thread_skipped_for_a_missing_rollout`
  - AC3: Given a thread that spent tokens after the run opened and whose rollout file is missing, when the meter reads the workspace, then the reading is tokens None with a reason naming that thread and its rollout, as it is today. Fails on: this run's own spend skipped as if it were an old thread's. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_meter_codex.py::CodexMeterTests::test_a_thread_that_spent_in_this_run_with_no_rollout_is_still_unmetered`
- Independent review: qa-seat-BG1283-a2d82604cd252ad1f (qa) APPROVE (2026-12-10).
- Known issues:
  - unpriced (close gap): BG1283: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1283 --agent A`.
- Accountable: Darren Benson, who signed its report on 2026-12-10 over fingerprint 00131335af34666a.
- Report: RPT0056.

### BG1319: Five Copilot model ids priced from the shared OpenAI entries stay token-priced under `pricing.copilot_billing: requests`, so a request-billed Copilot run on one of them is billed twice

- What changed: Five Copilot model ids priced from the shared OpenAI entries stay token-priced under `pricing.copilot_billing: requests`, so a request-billed Copilot run on one of them is billed twice (2 points).
- Criteria passed:
  - AC1: Given `pricing.copilot_billing: requests` and a Copilot run on gpt-6-luna with premium requests recorded, when the sprint report prices the run, then the reading carries a request cost and no token cost, with the 'plan bills by request' reason. Fails on: the run priced both per token and per premium request. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_report_usd.py::ReportUsdTests::test_a_request_billed_copilot_run_on_a_shared_openai_id_is_priced_by_requests_alone`
  - AC2: Given the same setting, when a Copilot reading is priced on each of gpt-6.1-sol, gpt-6.1-terra, gpt-6-astra, gpt-6-luna and gpt-5.3-codex, then each is unpriced by token whichever block holds its id. Fails on: the basis applied by price block, so an id outside the Copilot block stays token-priced. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_prices.py::CopilotTokenPriceTests::test_each_shared_id_is_unpriced_by_token_for_a_copilot_reading_under_request_billing`
  - AC3: Given the same setting, when a Codex CLI reading on gpt-6-luna is priced, then it keeps its token price at OpenAI's rate. Fails on: the fix dropping the token price of a shared id for every harness. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_report_usd.py::ReportUsdTests::test_a_codex_reading_on_a_shared_id_keeps_its_token_price_under_request_billing`
- Independent review: qa-seat-BG1319-a75c31490903fba8b (qa) APPROVE (2026-12-10).
- Known issues:
  - unpriced (close gap): BG1319: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1319 --agent A`.
- Accountable: Darren Benson, who signed its report on 2026-12-10 over fingerprint 00131335af34666a.
- Report: RPT0056.

### BG1435: retitle leaves a reference-style link definition and a link in the project-root README dangling, while its changelog says it finds every link to the renamed file

- What changed: retitle leaves a reference-style link definition and a link in the project-root README dangling, while its changelog says it finds every link to the renamed file (2 points).
- Criteria passed:
  - AC1: Given an artefact linked from the project-root README and from a reference-style definition, when it is retitled, then both links point at the new name. Fails on: either left dangling while retitle exits 0. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_retitle_reference_links.py::RetitleReferenceLinkTests`
- Independent review: qa-seat-BG1435-a81627635757e9159 (qa) APPROVE (2026-12-10).
- Known issues:
  - unpriced (close gap): BG1435: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1435 --agent A`.
- Accountable: Darren Benson, who signed its report on 2026-12-10 over fingerprint 00131335af34666a.
- Report: RPT0056.

### BG1466: A signed report's signoff principal and signed_at figures still read not yet signed, though the evidence schema says they hold who signed and when

- What changed: A signed report's signoff principal and signed_at figures still read not yet signed, though the evidence schema says they hold who signed and when (2 points).
- Criteria passed:
  - AC1: Given a run closed and then signed with `sprint sign`, when the signed report of record is read beside reference-evidence-schema.md, then every `signoff` figure holds what the schema's row says a signed record holds: either the signer, the time and the fingerprint of the `signature` block, or the value frozen at the close with the row naming `signature` as the block to read. Fails on: the schema describing `signoff.principal` or `signoff.signed_at` as who signed and when while a signed record reads not yet signed. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_sprint_report.py::SignoffFiguresMatchTheSchemaTests::test_a_signed_records_signoff_figures_read_as_the_schema_says`
  - AC2: Given a report built and not yet signed, when its record is read, then its `signoff` figures read not yet signed and it carries no `signature` block, as the schema says. Fails on: the fix stamping a signer into a report nobody signed, or changing the page a signature's fingerprint covers. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_sprint_report.py::SignoffFiguresMatchTheSchemaTests::test_an_unsigned_report_reads_not_yet_signed`
- Independent review: qa-seat-BG1466-a4aa6f393598969ef (qa) APPROVE (2026-12-10).
- Known issues:
  - unpriced (close gap): BG1466: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1466 --agent A`.
- Accountable: Darren Benson, who signed its report on 2026-12-10 over fingerprint 00131335af34666a.
- Report: RPT0056.

### BG1467: A review-cap carry bug copies the carried unit's Affects verbatim, so it declares the unit's changelog fragment, not its own

- What changed: A review-cap carry bug copies the carried unit's Affects verbatim, so it declares the unit's changelog fragment, not its own (1 point).
- Criteria passed:
  - AC1: Given a unit whose Affects names changelog.d/<unit>.md, rejected at the review cap, when critic.py files its carry bug, then the bug's Affects names changelog.d/<bug id>.md in that entry's place and does not name the unit's fragment. Fails on: the carried unit's fragment copied verbatim into the bug. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_critic.py::CarryBugAffectsTests::test_the_carry_bug_declares_its_own_fragment`
  - AC2: Given the same carry, when the bug is read, then every other Affects entry of the carried unit is present unchanged and in order. Fails on: the rewrite dropping or altering a source or test path. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_critic.py::CarryBugAffectsTests::test_the_other_affects_entries_are_carried_unchanged`
- Independent review: qa-seat-BG1467-af2b554a0f8484dd2 (qa) APPROVE (2026-12-10).
- Known issues:
  - unpriced (close gap): BG1467: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1467 --agent A`.
- Accountable: Darren Benson, who signed its report on 2026-12-10 over fingerprint 00131335af34666a.
- Report: RPT0056.

### BG1566: The generated reference catalogue in help/references.md links all 58 references to paths that do not exist

- What changed: The generated reference catalogue in help/references.md links all 58 references to paths that do not exist (3 points).
- Criteria passed:
  - AC1: Given the skill directory, when `docgen.py references` renders the catalogue, then every link target resolves to an existing file relative to the help directory that holds the page, and the committed help/references.md matches the regenerated output. Fails on: a row linking the bare file name, which resolves under help/ to nothing. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_docgen.py::ReferenceIndexTests::test_every_rendered_target_exists_relative_to_the_help_page`
  - AC2: Given a fixture skill tree whose help page links a sibling file that does not exist, when `tools/check_links.py` runs, then it reports the link with the linking file and exits non-zero. Fails on: the links lane printing that all markdown links resolve over a plain relative link to a missing file. Verify: `pytest tools/tests/test_check_links.py::HelpPageFileLinkTests::test_a_help_page_linking_a_missing_sibling_is_reported`
  - AC3: Given the same fixture with a help page linking an existing file in the parent directory, and an artefact body outside the skill tree linking a missing file the workspace-scoped pass already exempts, when the checker runs, then neither is reported by the new pass. Fails on: the new pass refusing a correct parent-directory link, or widening the artefact-body pass beyond its stated scope. Verify: `pytest tools/tests/test_check_links.py::HelpPageFileLinkTests::test_a_parent_directory_link_passes_and_the_body_pass_scope_is_kept`
- Independent review: qa-seat-BG1566-aabce0a1c9fa733f6 (qa) APPROVE (2026-12-10).
- Known issues:
  - unpriced (close gap): BG1566: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1566 --agent A`.
- Accountable: Darren Benson, who signed its report on 2026-12-10 over fingerprint 00131335af34666a.
- Report: RPT0056.

### BG1793: lib/lanes.py `_bounded` arms its watchdog only after Popen returns, so a lane process that dies between the two leaves the command it started running

- What changed: lib/lanes.py `_bounded` arms its watchdog only after Popen returns, so a lane process that dies between the two leaves the command it started running (2 points).
- Criteria passed:
  - AC1: A lane process killed after `_bounded` has started its command and before it would have armed the watchdog leaves no member of the command's group running once the grace has passed, on the `_bounded` path and on the CLI path. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_lane_land_commit_timeout_group.py`
- Independent review: qa-seat-BG1793-abe9bbf21387682eb (qa) APPROVE (2026-12-10).
- Known issues:
  - unpriced (close gap): BG1793: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1793 --agent A`.
- Accountable: Darren Benson, who signed its report on 2026-12-10 over fingerprint 00131335af34666a.
- Report: RPT0056.

### BG1829: A Copilot run's report names Claude transcripts and offers a lane return --agent remedy that cannot work on Copilot

- What changed: A Copilot run's report names Claude transcripts and offers a lane return --agent remedy that cannot work on Copilot (1 point).
- Criteria passed:
  - AC1: Given a run metered by copilot with an unpriced unit, when the report is rendered, then neither the priced note nor the Cost by role line names a Claude transcript or the Claude projects store, and the unit's remedy is not lane return --agent; a run metered by claude keeps today's wording Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_sprint_report.py::CopilotRunWordingTests::test_copilot_run_names_no_claude_transcript_or_agent_remedy`
- Independent review: qa-seat-BG1829-ad69850b01a535a5e (qa) APPROVE (2026-12-10).
- Known issues:
  - unpriced (close gap): BG1829: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1829 --agent A`.
- Accountable: Darren Benson, who signed its report on 2026-12-10 over fingerprint 00131335af34666a.
- Report: RPT0056.

### BG1833: Every commit in a clone with no gate host is refused by repo-writes, because the unit-tests lane writes sdlc-studio/.local/suite-durations.json inside the guard's window

- What changed: Every commit in a clone with no gate host is refused by repo-writes, because the unit-tests lane writes sdlc-studio/.local/suite-durations.json inside the guard's window (1 point).
- Criteria passed:
  - AC1: The unit-tests lane writing its durations record leaves repo-writes green, while a fixture write into .local/ beside it is still reported Verify: `pytest tools/tests/test_repo_writes.py`
- Independent review: qa-seat-BG1833-a7e57dd8792cfcb6f (qa) APPROVE (2026-12-10).
- Known issues:
  - unpriced (close gap): BG1833: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1833 --agent A`.
- Accountable: Darren Benson, who signed its report on 2026-12-10 over fingerprint 00131335af34666a.
- Report: RPT0056.

### BG1835: BG1829 did not converge in review: round 2 REJECT findings

- What changed: BG1829 did not converge in review: round 2 REJECT findings (1 point).
- Criteria passed:
  - AC5: BG1829 AC1 still passes: Given a run metered by copilot with an unpriced unit, when the report is rendered, then neither the priced note nor the Cost by role line names a Claude transcript or the Claude projects store, and the unit's remedy is not lane return --agent; a run metered by claude keeps today's wording Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_sprint_report.py::CopilotRunWordingTests::test_copilot_run_names_no_claude_transcript_or_agent_remedy`
- Criteria not ticked: AC1, AC2, AC3, AC4.
- Independent review: qa-seat-BG1835-ad69850b01a535a5e (qa) APPROVE (2026-12-10).
- Known issues:
  - unpriced (close gap): BG1835: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1835 --agent A`.
- Accountable: Darren Benson, who signed its report on 2026-12-10 over fingerprint 00131335af34666a.
- Report: RPT0056.

### BG1839: artifact.py new --type workflow appends the row to the Completed Workflows table, so detect reports index-status-column on a fresh project

- What changed: artifact.py new --type workflow appends the row to the Completed Workflows table, so detect reports index-status-column on a fresh project (2 points).
- Criteria passed:
  - AC1: Given a project with the shipped workflow index, when artifact.py new --type workflow creates a workflow, then its row is in the table that has a Status column and reconcile.py detect reports no index-status-column drift Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_artifact.py::WorkflowIndexPlacementTests::test_new_workflow_lands_in_the_status_table_and_detect_is_clean`
- Independent review: qa-seat-BG1839-a3bd182374f136d1a (qa) APPROVE (2026-12-10).
- Known issues:
  - unpriced (close gap): BG1839: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1839 --agent A`.
- Accountable: Darren Benson, who signed its report on 2026-12-10 over fingerprint 00131335af34666a.
- Report: RPT0056.

### BG1840: reconcile reports a held Deps cell on every apply when an epic depends on a ULID epic that has no file, because the derived spelling drops the dash

- What changed: reconcile reports a held Deps cell on every apply when an epic depends on a ULID epic that has no file, because the derived spelling drops the dash (1 point).
- Criteria passed:
  - AC1: Given a v3 epic whose Blocked By names a ULID epic with no file, when reconcile.py apply derives its Deps cell, then the cell is written and read as the dashed id and no held-cell warning is printed on a repeat apply Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_epic_index_derivation.py::UlidDepWithoutFileTests::test_a_fileless_ulid_dependency_is_spelled_with_its_dash_and_does_not_warn`
- Independent review: qa-seat-BG1840-ab928f92e0aab7e24 (qa) APPROVE (2026-12-10).
- Known issues:
  - unpriced (close gap): BG1840: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1840 --agent A`.
- Accountable: Darren Benson, who signed its report on 2026-12-10 over fingerprint 00131335af34666a.
- Report: RPT0056.

### BG1842: A test-spec's Spec cell is never re-synced from its heading, by reconcile fields or by artifact retitle, because both look for a Title column

- What changed: A test-spec's Spec cell is never re-synced from its heading, by reconcile fields or by artifact retitle, because both look for a Title column (2 points).
- Criteria passed:
  - AC1: Given a test-spec whose heading title differs from its index row's Spec cell, when reconcile.py fields --apply runs, then the Spec cell holds the heading title Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_reconcile.py::SpecColumnResyncTests::test_fields_updates_the_spec_cell`
  - AC2: Given a test-spec index row, when artifact.py retitle renames the test-spec, then the row's Spec cell holds the new title Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_reconcile.py::SpecColumnResyncTests::test_retitle_updates_the_spec_cell`
- Independent review: qa-seat-BG1842-a27c3cc89bcd389dc (qa) APPROVE (2026-12-10).
- Known issues:
  - unpriced (close gap): BG1842: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1842 --agent A`.
- Accountable: Darren Benson, who signed its report on 2026-12-10 over fingerprint 00131335af34666a.
- Report: RPT0056.

### BG1860: lessons close still breaks MD032 after an ordered list item or an indented continuation line

- What changed: lessons close still breaks MD032 after an ordered list item or an indented continuation line (2 points).
- Criteria passed:
  - AC1: A close after an ordered item or an indented continuation leaves the log clean under markdownlint Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_lessons_close_ordered_item.py`
- Independent review: qa-seat-BG1860-ab54878427464d51b (qa) APPROVE (2026-12-10).
- Known issues:
  - unpriced (close gap): BG1860: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1860 --agent A`.
- Accountable: Darren Benson, who signed its report on 2026-12-10 over fingerprint 00131335af34666a.
- Report: RPT0056.

### BG1869: the review-currency carve-out excuses an added line that merely mentions a close-owned field name

- What changed: the review-currency carve-out excuses an added line that merely mentions a close-owned field name (2 points).
- Criteria passed:
  - AC1: An added line that mentions a close-owned field name but is not that field's own line is read as review content Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_gate_close_owned_git_config.py::FieldKeyMatchTests`
- Independent review: qa-seat-BG1869-a0880b9304ff850b4 (qa) APPROVE (2026-12-10); engineering-seat-BG1869-aa0da24989a5b59b0 (engineering) APPROVE (2026-12-10).
- Known issues:
  - unpriced (close gap): BG1869: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1869 --agent A`.
- Accountable: Darren Benson, who signed its report on 2026-12-10 over fingerprint 00131335af34666a.
- Report: RPT0056.

### BG1900: The push gate is red on main: the BG1319 repair's `harness_billing` mark is not in the evidence annex, and BG0984 added a bare report read

- What changed: The push gate is red on main: the BG1319 repair's `harness_billing` mark is not in the evidence annex, and BG0984 added a bare report read (1 point).
- Criteria passed:
  - AC1: A report filed on main conforms to the evidence annex, with a catalogue row for every envelope mark `build_report` writes Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_evidence_annex_report.py::ReportAnnexTests::test_a_filed_report_conforms_to_the_annex`
  - AC2: No tree-walking scanner reads an artefact body bare Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_repo_hygiene.py::BareArtefactReadSweepTests::test_no_bare_artefact_body_reads_in_scanners`
- Independent review: Sam Eriksson (qa) APPROVE (2026-12-12).
- Known issues:
  - unpriced (close gap): BG1900: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1900 --agent A`.
- Accountable: Darren Benson, who signed its report on 2026-12-12 over fingerprint c9eaf45919cda86c.
- Report: RPT0057.

### BG1613: ci.wait_timeout_minutes has no reader: the trunk guidance's wait fence hardcodes `timeout 30m`, so a project's override changes nothing

- What changed: ci.wait_timeout_minutes has no reader: the trunk guidance's wait fence hardcodes `timeout 30m`, so a project's override changes nothing (1 point).
- Criteria passed:
  - AC1: The `trunk` wait fence in `reference-code.md` takes its timeout from `ci.wait_timeout_minutes` (a placeholder or variable naming the key, with its default of 30 stated beside it) and holds no literal minute figure such as `timeout 30m`, so a project that sets `ci: {wait_timeout_minutes: 5}` is told to wait 5 minutes. Fails on: any `timeout <n>m` literal left in the trunk section's fence. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_trunk_ci_wait_guidance.py::TrunkCiWaitGuidanceTests::test_the_wait_fence_reads_its_timeout_from_the_config_key`
  - AC2: The shipped agent-instructions template's wait sentence names `ci.wait_timeout_minutes` as the bound on the blocking wait, and the template stays within its 5,000-character cap. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_trunk_ci_wait_guidance.py::TrunkCiWaitGuidanceTests::test_the_agent_instructions_template_names_the_wait_timeout_key`
- Independent review: qa-seat-BG1613 (qa) APPROVE (2026-12-11).
- Known issues:
  - unpriced (close gap): BG1613: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1613 --agent A`.
- Accountable: Darren Benson, who signed its report on 2026-12-12 over fingerprint c9eaf45919cda86c.
- Report: RPT0057.

### BG1615: mutation.py run --edits counts an edit that does not compile as killed and exits 0, and silently ignores --format and --max-mutations

- What changed: mutation.py run --edits counts an edit that does not compile as killed and exits 0, and silently ignores --format and --max-mutations (2 points).
- Criteria passed:
  - AC1: Given an edits list whose replacement leaves a Python target unable to compile, when `mutation.py run --edits <list> --scope <id>` runs, then that entry's line and report row are not `killed` (an invalid or `error` result whose reason names the compile failure), its test is not run on the broken file, and the command exits 1. Fails on: the entry read as killed, or exit 0. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_mutation_runner.py::MutationRunnerTests::test_an_edit_that_does_not_compile_is_reported_invalid_not_killed`
  - AC2: `mutation.py run --edits <list> --scope <id>` given `--format` or `--max-mutations` refuses in one stderr line naming the flag, exits 2 and runs nothing, as it already does for `--files`, `--since` and `--test`. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_mutation_runner.py::MutationRunnerTests::test_format_and_max_mutations_are_refused_in_the_edits_mode`
  - AC3: An edit whose file is a symlink in the scratch copy is reported `not-applied` and never counted killed, and `mutation.py run --scope <id>` with no `--edits` is refused with exit 2; each is pinned by a test that fails if its guard is removed. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_mutation_runner.py::MutationRunnerTests::test_a_symlinked_target_and_scope_without_edits_are_refused`
- Independent review: qa-seat-BG1615 (qa) APPROVE (2026-12-11).
- Known issues:
  - unpriced (close gap): BG1615: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1615 --agent A`.
- Accountable: Darren Benson, who signed its report on 2026-12-12 over fingerprint c9eaf45919cda86c.
- Report: RPT0057.

### BG1642: config.py show prints a RuntimeError traceback without PyYAML instead of the one-line refusal

- What changed: config.py show prints a RuntimeError traceback without PyYAML instead of the one-line refusal (2 points).
- Criteria passed:
  - AC1: Given a project with no `.config.yaml` and PyYAML hidden (a `yaml.py` raising ImportError on PYTHONPATH), when `config.py show` runs, then it exits 1 with nothing on stdout and one stderr line naming PyYAML and `pip install pyyaml`, with no `Traceback`. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_config.py::RequiredPyYamlTests::test_show_without_a_project_config_refuses_in_one_line`
  - AC2: `config.get` with no project config and PyYAML hidden still degrades to the supplied default with its one-line warning (BG0093 kept), with the import hidden for real rather than by patching `_yaml`. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_config.py::GracefulDegradeTests::test_get_degrades_without_pyyaml_and_no_project_config`
  - AC3: The reference-page check in `tools/tests/test_config_refusal_pages.py` reports a paragraph whose PyYAML sentence denies the refusal ("does not refuse", "never refuses") as a finding, and its `_EXIT_1` rule and negation-adjacency window are each pinned by a case that fails when the rule is loosened. Verify: `pytest tools/tests/test_config_refusal_pages.py::ReferencePagesPyYamlTests::test_a_denied_refusal_and_the_exit_and_negation_rules_are_pinned`
- Independent review: qa-seat-BG1642 (qa) APPROVE (2026-12-11).
- Known issues:
  - unpriced (close gap): BG1642: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1642 --agent A`.
- Accountable: Darren Benson, who signed its report on 2026-12-12 over fingerprint c9eaf45919cda86c.
- Report: RPT0057.

### BG1665: critic.py record refuses a parallel second seat's verdict once the first seat's REJECT is recorded, so its REJECT never reaches the ledger

- What changed: critic.py record refuses a parallel second seat's verdict once the first seat's REJECT is recorded, so its REJECT never reaches the ledger (3 points).
- Criteria passed:
  - AC1: Given a top-risk-class unit whose qa and engineering seats both judged the same delivery and whose qa REJECT is recorded at round 1, when the engineering seat's REJECT on that delivery is recorded with `critic.py record --from-verdict`, then it is written beside the qa row at round 1, not refused, and the ledger shows both seats' rows. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_second_seat.py::ParallelSeatRoundTests::test_a_parallel_second_seat_reject_records_at_the_first_seat_round`
  - AC2: After both seats rejected round 1, each rejecting seat may record its round-2 verdict on the repair under the cap, and the unit is not moved to Fixed until both have approved; a reviewer who did not reject is still refused round 2, and a verdict from another seat on a later delivery after a REJECT is still refused as today. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_second_seat.py::ParallelSeatRoundTests::test_both_rejecting_seats_judge_round_two_and_others_are_still_refused`
- Independent review: qa-seat-BG1665 (qa) APPROVE (2026-12-11).
- Known issues:
  - unpriced (close gap): BG1665: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1665 --agent A`.
- Accountable: Darren Benson, who signed its report on 2026-12-12 over fingerprint c9eaf45919cda86c.
- Report: RPT0057.

### BG1671: init.py writes no personas.standard, so a project created at the persona-standard release is switched to report mode by its first later project upgrade

- What changed: init.py writes no personas.standard, so a project created at the persona-standard release is switched to report mode by its first later project upgrade (1 point).
- Criteria passed:
  - AC1: `init.py run` writes `personas: {standard: block}` into a new project's `sdlc-studio/.config.yaml` (from its config template), so the setting is explicit from the start. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_init.py::InitTests::test_init_writes_personas_standard_block`
  - AC2: Given a project created by `init.py run` that later gains its own persona or seat cards, when `project_upgrade.py --apply` runs, then `personas.standard` stays `block` and the dry run lists no `standard: report` write; a project with its own cards and no setting still gets `standard: report` (US1322 kept). Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_persona_standard_mode.py::PersonaStandardModeTests::test_an_initialised_project_keeps_block_through_an_upgrade`
- Independent review: qa-seat-BG1671 (qa) APPROVE (2026-12-11).
- Known issues:
  - unpriced (close gap): BG1671: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1671 --agent A`.
- Accountable: Darren Benson, who signed its report on 2026-12-12 over fingerprint c9eaf45919cda86c.
- Report: RPT0057.

### BG1679: transition.py moves a story from Draft to Ready without checking its Definition of Ready, so Draft to Ready to Done skips the gate BG0954 adds

- What changed: transition.py moves a story from Draft to Ready without checking its Definition of Ready, so Draft to Ready to Done skips the gate BG0954 adds (2 points).
- Criteria passed:
  - AC1: Given a Draft story with criteria but no `Affects` and no `Points`, when `transition.py set --id <story> --status Ready` runs, then it exits non-zero, names each unmet Definition of Ready item, and leaves the Status line Draft, so Draft to Ready to Done is refused at the first step. Fails on: the move to Ready succeeding. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_transition.py::DraftToReadyGateTests::test_draft_to_ready_refused_without_affects_or_points`
  - AC2: Given a Draft story that meets the Definition of Ready, or misses it but records `> **Decision-Override:** <reason>`, or misses only an item `definition-of-ready.md` downgrades, when it is set to Ready, then the move succeeds, and an override or downgrade is reported in the output as the Draft to Done gate reports it. Fails on: a ready, overridden or downgraded story refused. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_transition.py::DraftToReadyGateTests::test_ready_overridden_or_downgraded_story_moves_to_ready`
- Independent review: qa-seat-BG1679 (qa) APPROVE (2026-12-11).
- Known issues:
  - unpriced (close gap): BG1679: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1679 --agent A`.
- Accountable: Darren Benson, who signed its report on 2026-12-12 over fingerprint c9eaf45919cda86c.
- Report: RPT0057.

### BG1696: sprint drive's headless review passes no effort, while the sprint report says the reviewer ran at the plan's stamp

- What changed: sprint drive's headless review passes no effort, while the sprint report says the reviewer ran at the plan's stamp (3 points).
- Criteria passed:
  - AC1: Given a plan row stamping a reviewer effort and a harness `lanes.effort_carried` gives a flag for (the table patched in the test, since `HEADLESS_EFFORT_FLAGS` is empty today), when `sprint drive` runs the unit's review step, then the headless command carries the stamped reviewer effort, read from the row's `reviewer` key, not its `builder` key. Fails on: the review command built with no effort argument. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_drive_review_effort.py::DriveReviewEffortTests::test_review_command_carries_stamped_reviewer_effort`
  - AC2: Given a run whose units were reviewed by `sprint drive` on a harness whose command carries no effort flag, under a reviewer stamp other than `inherit`, when `sprint_report.py` composes the page, then `effort_reviewer` states those units as configured and not applied, naming the harness, as `effort_builder` does for a headless lane build. Fails on: `effort_reviewer` reporting the plan's stamp as the effort the reviewer was dispatched at. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_report_effort.py::ReportEffortTests::test_drive_reviewer_without_effort_flag_reported_not_applied`
- Independent review: qa-seat-BG1696 (qa) APPROVE (2026-12-11).
- Known issues:
  - unpriced (close gap): BG1696: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1696 --agent A`.
- Accountable: Darren Benson, who signed its report on 2026-12-12 over fingerprint c9eaf45919cda86c.
- Report: RPT0057.

### BG1722: `conformance.adopt_after` takes a schema v3 cutoff on a schema v2 project, so the conformance lane exempts every sequential unit

- What changed: `conformance.adopt_after` takes a schema v3 cutoff on a schema v2 project, so the conformance lane exempts every sequential unit (2 points).
- Criteria passed:
  - AC1: Given a schema v2 project whose `conformance.adopt_after` is a v3 id such as BG-01KX95QP, when conformance.py reads it, then it refuses the cutoff with the engagement floor's remedy (use a bare integer or a prefixed id) and exits non-zero. Fails on: the lane running with every sequential unit exempt. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_conformance.py::AdoptCutoffTests::test_v3_cutoff_refused_on_schema_v2_project`
  - AC2: Given the same schema v2 project, when validate.py reads the cutoff for its no-ac exemption, then it refuses it with the same remedy and exits non-zero. Fails on: a sequential story with no criteria exempted by the v3 cutoff. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_validate.py::ValidateFileTests::test_v3_adopt_after_refused_on_schema_v2_project`
  - AC3: Given a schema v3 project with the same cutoff, when conformance.py and validate.py read it, then it is honoured as today: ids in an earlier timestamp bucket are exempt and later ones judged. Fails on: a v3 project refused. Verify: `shell python3 -m pytest -q .claude/skills/sdlc-studio/scripts/tests/test_conformance.py::AdoptCutoffTests::test_v3_cutoff_honoured_on_schema_v3_project .claude/skills/sdlc-studio/scripts/tests/test_validate.py::ValidateFileTests::test_v3_adopt_after_honoured_on_schema_v3_project`
- Independent review: qa-seat-BG1722 (qa) APPROVE (2026-12-11).
- Known issues:
  - unpriced (close gap): BG1722: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1722 --agent A`.
- Accountable: Darren Benson, who signed its report on 2026-12-12 over fingerprint c9eaf45919cda86c.
- Report: RPT0057.

### BG1733: transition.py drops a status decoration such as '(partially superseded)' on every move

- What changed: transition.py drops a status decoration such as '(partially superseded)' on every move (2 points).
- Criteria passed:
  - AC1: Given an RFC whose status is 'Accepted (partially superseded)', when `transition.py set --id <RFC> --status Delivered` runs, then the Status line reads 'Delivered (partially superseded)' and the command's output says the decoration was carried. Fails on: the Status line reading 'Delivered' with the note gone. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_transition.py::StatusDecorationCarryTests::test_decoration_carried_onto_new_status_and_reported`
  - AC2: Given the same RFC, when the caller passes a status with its own decoration, such as 'Delivered (superseded in part by RFC0012)', then the Status line reads exactly the caller's value and the old decoration is not appended. Fails on: two decorations, or the caller's replaced by the old one. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_transition.py::StatusDecorationCarryTests::test_caller_decoration_replaces_old_one`
  - AC3: Given a story whose status is 'Done (v2.83.0)', a release-tag decoration, when it is moved to 'Open' or any non-terminal status, then the Status line reads 'Open' with no release tag carried. Fails on: 'Open (v2.83.0)'. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_transition.py::StatusDecorationCarryTests::test_release_tag_is_not_carried_onto_a_reopened_status`
- Independent review: qa-seat-BG1733 (qa) APPROVE (2026-12-11).
- Known issues:
  - unpriced (close gap): BG1733: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1733 --agent A`.
- Accountable: Darren Benson, who signed its report on 2026-12-12 over fingerprint c9eaf45919cda86c.
- Report: RPT0057.

### BG1738: A run whose sessions all run on Claude and hold their subagents drops a claude -p lane run's delegated total

- What changed: A run whose sessions all run on Claude and hold their subagents drops a claude -p lane run's delegated total (2 points).
- Criteria passed:
  - AC1: Given a run whose session stamps all include their subagents and a lane-run delegated record (untagged, provenance `lanes.HARNESS_OUTPUT`, as `sprint lane run` writes on return), when `retro.py` captures the run's actual, then its token total includes the lane run's tokens and its basis names the lane-run total as added. Fails on: the lane run's tokens missing from the total. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_retro.py::LaneRunDelegatedTotalTests::test_lane_run_total_added_when_every_reading_holds_subagents`
  - AC2: Given the same run, when `sprint_report.py` composes the page, then `tokens_total` and the Tokens actual include the lane run's tokens and equal the retro's figure. Fails on: the report and the retro disagreeing, or either dropping the lane-run total. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_sprint_report.py::LaneRunDelegatedTotalTests::test_lane_run_total_added_when_every_reading_holds_subagents`
  - AC3: Given the same stamps and an in-session subagent's delegated record (untagged, not a lane run), when either script totals the run, then that record is still left out as already in the reading. Fails on: an in-session subagent's spend counted twice. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_retro.py::LaneRunDelegatedTotalTests::test_in_session_subagent_record_still_excluded`
- Independent review: qa-seat-BG1738 (qa) APPROVE (2026-12-11).
- Known issues:
  - unpriced (close gap): BG1738: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1738 --agent A`.
- Accountable: Darren Benson, who signed its report on 2026-12-12 over fingerprint c9eaf45919cda86c.
- Report: RPT0057.

### BG1741: The retro judges a run whole from another harness's session when the closing session has no closing stamp, and drops a supplied delegated total

- What changed: The retro judges a run whole from another harness's session when the closing session has no closing stamp, and drops a supplied delegated total (2 points).
- Criteria passed:
  - AC1: A Claude closing capture that reads the main thread only, whose session carries no closing stamp, beside an opencode session stamped as holding its subagents: an untagged supplied delegated total of 300 is added to `retro.py accuracy --tokens-from-harness`'s figure, and the basis does not say the subagents are already in the reading. Fails on: the 300 dropped as already counted Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_retro.py::HarnessBasisTests::test_an_untagged_total_is_added_when_the_closing_session_has_no_closing_stamp`
  - AC2: Where the closing capture itself holds its subagents and every stamped session does too, the untagged supplied total is still left out and the basis says so, as today. Fails on: the fix adding a total the reading already holds Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_retro.py::HarnessBasisTests::test_an_untagged_total_is_left_out_when_the_closing_capture_holds_its_subagents`
- Independent review: qa-seat-BG1741 (qa) APPROVE (2026-12-11).
- Known issues:
  - unpriced (close gap): BG1741: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1741 --agent A`.
- Accountable: Darren Benson, who signed its report on 2026-12-12 over fingerprint c9eaf45919cda86c.
- Report: RPT0057.

### BG1754: A story moved to Blocked by decision defer --block stays Blocked after its last blocking decision is resolved

- What changed: A story moved to Blocked by decision defer --block stays Blocked after its last blocking decision is resolved (3 points).
- Criteria passed:
  - AC1: A story moved to Blocked by `sprint decision defer --block`: when `sprint decision resolve` answers its last open blocking decision, the story's Status returns to the status it held before the block. Fails on: the story left Blocked Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_sprint_decision.py::DeferBlockTests::test_resolving_the_last_blocking_decision_restores_the_prior_status`
  - AC2: A story with two blocking decisions open stays Blocked, and stays in `blocked_units`, when only the first is resolved. Fails on: the status restored while a blocking decision is still open Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_sprint_decision.py::DeferBlockTests::test_a_story_stays_blocked_while_another_blocking_decision_is_open`
  - AC3: A unit with two decisions deferred stays in `deferred_units` after the first is resolved, and leaves it when the last is. Fails on: the unit dropped from `deferred_units` with a decision still open Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_sprint_decision.py::DeferBlockTests::test_deferred_units_keeps_a_unit_while_any_of_its_decisions_is_open`
- Independent review: qa-seat-BG1754 (qa) APPROVE (2026-12-11).
- Known issues:
  - unpriced (close gap): BG1754: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1754 --agent A`.
- Accountable: Darren Benson, who signed its report on 2026-12-12 over fingerprint c9eaf45919cda86c.
- Report: RPT0057.

### BG1755: The prose escaper spans a bare URL written straight against an author's code span so the two spans touch

- What changed: The prose escaper spans a bare URL written straight against an author's code span so the two spans touch (2 points).
- Criteria passed:
  - AC1: Prose holding an author's code span followed directly by a bare http(s) URL (`` `foo`https://example.com/a ``): after `_md_safe` the author's span is unchanged, no span the escaper makes touches it, the URL's text is intact, and the line raises no markdownlint MD034 (bare URL). Fails on: the URL spanned whole straight after the author's closing backtick, so the two spans touch Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_file_finding.py::MdSafeProseTests::test_a_bare_url_after_an_author_span_is_not_spanned_against_it`
  - AC2: The same holds for a bare URL written directly before an author's code span, the URL ending where the author's opening backtick begins. Fails on: the URL span touching the author's span on its other side Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_file_finding.py::MdSafeProseTests::test_a_bare_url_before_an_author_span_is_not_spanned_against_it`
- Independent review: qa-seat-BG1755 (qa) APPROVE (2026-12-11).
- Known issues:
  - unpriced (close gap): BG1755: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1755 --agent A`.
- Accountable: Darren Benson, who signed its report on 2026-12-12 over fingerprint c9eaf45919cda86c.
- Report: RPT0057.

### BG1756: A plan refused for a criteria problem other than a missing Verify line names only the Affects and Points template

- What changed: A plan refused for a criteria problem other than a missing Verify line names only the Affects and Points template (2 points).
- Criteria passed:
  - AC1: A batch unit with Affects and Points whose criteria are tool-derived (`ac_why` `derived-only`), still the placeholder, or absent: `sprint plan`'s refusal names the criteria repair (authored criteria, each with a `Verify:` line) and does not print the Affects and Points template, which that unit already satisfies. Fails on: the refusal printing only the Affects and Points templates Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_sprint.py::BreakdownGateTests::test_the_refusal_names_the_criteria_fix_for_derived_placeholder_and_missing_criteria`
  - AC2: A unit refused for an `unparseable-verifier` criterion gets the `Verify:` line repair beside the runner's message, not only the field template. Fails on: no Verify repair printed for a refused verifier Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_sprint.py::BreakdownGateTests::test_the_refusal_names_the_verify_fix_for_an_unparseable_verifier`
  - AC3: Every reason `sprint.ac_miss_vocabulary()` lists has a repair `_breakdown_fix` prints for it. Fails on: a reason added to the vocabulary with no named repair Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_sprint.py::BreakdownGateTests::test_every_criteria_reason_has_a_named_repair`
- Independent review: qa-seat-BG1756 (qa) APPROVE (2026-12-11).
- Known issues:
  - unpriced (close gap): BG1756: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1756 --agent A`.
- Accountable: Darren Benson, who signed its report on 2026-12-12 over fingerprint c9eaf45919cda86c.
- Report: RPT0057.

### BG1787: After a release cut folds the last fragment, the changelog.d directory leaves the tree and the fragment check passes every commit until a fragment is written

- What changed: After a release cut folds the last fragment, the changelog.d directory leaves the tree and the fragment check passes every commit until a fragment is written (2 points).
- Criteria passed:
  - AC1: After `changelog.compose(root, apply=True)` (the fold `release_cut.py changelog-cut` runs) consumes the last fragment, `changelog.d/` still exists and still holds a tracked keep file that compose neither folds nor removes Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_changelog_cut_keeps_dir.py::ChangelogCutKeepsDirTests::test_folding_the_last_fragment_leaves_the_keep_file`
  - AC2: In a git repo whose `changelog.d/` holds only the keep file (the state right after a cut), `changelog.required` refuses a commit that stages a code file and no fragment, naming `changelog.d/<ID>.md` Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_changelog_cut_keeps_dir.py::ChangelogCutKeepsDirTests::test_a_code_commit_after_a_cut_with_no_fragment_is_refused`
  - AC3: This repository tracks the keep file, so the fragment rule stays on across the next cut Verify: `shell git ls-files --error-unmatch changelog.d/.gitkeep`
- Independent review: qa-seat-BG1787 (qa) APPROVE (2026-12-11).
- Known issues:
  - unpriced (close gap): BG1787: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1787 --agent A`.
- Accountable: Darren Benson, who signed its report on 2026-12-12 over fingerprint c9eaf45919cda86c.
- Report: RPT0057.

### BG1850: `sprint.close_review_currency` sees less staleness than the review-current gate, so a close can drop the lane's debt as self-caused

- What changed: `sprint.close_review_currency` sees less staleness than the review-current gate, so a close can drop the lane's debt as self-caused (2 points).
- Criteria passed:
  - AC1: When the anchor's last commit is a sign stamp of its close-status block only, `close_review_currency` dates the anchor from the same prose commit as `gate._anchor_prose_commit`, so an artefact changed after that prose commit and not written by the close is in its `stale` list, as the review-current gate counts it Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_sprint.py::CloseSelfInvalidationTests::test_a_sign_stamp_on_the_anchor_does_not_hide_staleness_the_gate_counts`
  - AC2: In that BG1817 scenario `close_review_currency` returns `self_caused` False, so the close pre-flight and its gate step keep the review-current lane rather than skipping it as the close's own doing Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_sprint.py::CloseSelfInvalidationTests::test_a_stale_lane_behind_a_sign_stamp_is_not_attributed_to_the_close`
- Independent review: qa-seat-BG1850 (qa) APPROVE (2026-12-11).
- Known issues:
  - unpriced (close gap): BG1850: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1850 --agent A`.
- Accountable: Darren Benson, who signed its report on 2026-12-12 over fingerprint c9eaf45919cda86c.
- Report: RPT0057.

### BG1851: close --dry-run predicts refusals the real close does not make: a whole-workspace validate and reconcile drift

- What changed: close --dry-run predicts refusals the real close does not make: a whole-workspace validate and reconcile drift (3 points).
- Criteria passed:
  - AC1: When `_close_reconcile` reports drift, `close --dry-run` shows the reconcile step as carried to the report (the `note` icon, not `STOP`) and does not count it among its refusals, as `close` carries it as a known issue Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_close_dry_run_nonblocking.py::DryRunAgreesWithCloseOnReconcileAndValidateTests::test_reconcile_drift_is_previewed_as_carried_not_refused`
  - AC2: On a clean tree whose only validation errors lie in artefacts the real close's gate does not judge, `close --dry-run` prints no `STOP gate: validate` refusal and reaches the same validate verdict as the close's gate step Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_close_dry_run_nonblocking.py::DryRunAgreesWithCloseOnReconcileAndValidateTests::test_validate_preview_is_scoped_as_the_real_gate_scopes_it`
- Independent review: qa-seat-BG1851 (qa) APPROVE (2026-12-11); product-seat-BG1851-acd77859988f428eb (product) APPROVE (2026-12-11).
- Known issues: none recorded.
- Accountable: Darren Benson, who signed its report on 2026-12-12 over fingerprint c9eaf45919cda86c.
- Report: RPT0057.

### BG1852: sprint sign prints the dashless key, not the file's id, on a schema v3 project

- What changed: sprint sign prints the dashless key, not the file's id, on a schema v3 project (1 point).
- Criteria passed:
  - AC1: On a schema v3 project, `sprint sign` names each unit by its file's id (`sdlc_md.display_id`, for example `US-01M9C8PM`), never the dashless key, in its `sign: <id> -> <terminal>` progress line, its carried and stopped lines, and its `Refs:` trailer Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_sign_names_its_trailers.py::SignNamesV3FileIdsTests::test_v3_sign_lines_and_refs_trailer_name_the_file_id`
- Independent review: qa-seat-BG1852 (qa) APPROVE (2026-12-11).
- Known issues:
  - unpriced (close gap): BG1852: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1852 --agent A`.
- Accountable: Darren Benson, who signed its report on 2026-12-12 over fingerprint c9eaf45919cda86c.
- Report: RPT0057.

### BG1854: A re-close's pre-flight and close --dry-run read the previous attempt's goal panel

- What changed: A re-close's pre-flight and close --dry-run read the previous attempt's goal panel (1 point).
- Criteria passed:
  - AC1: On a re-close whose previous attempt recorded an UNANSWERED goal panel and whose seats have since recorded per-clause answers, `close --dry-run` does not list `goal-judged: goal panel silent` Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_sprint_sign_readiness.py::GoalPanelCloseOrderTests::test_a_re_close_dry_run_does_not_read_the_previous_attempts_panel`
  - AC2: `close_preflight` on that re-close ignores the recorded `close_goal_judgement` in its checklist rows and leaves the run state's recorded judgement unchanged (the pre-flight stays read-only) Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_sprint_sign_readiness.py::GoalPanelCloseOrderTests::test_a_re_close_preflight_ignores_the_previous_panel_and_writes_nothing`
- Independent review: qa-seat-BG1854 (qa) APPROVE (2026-12-11).
- Known issues:
  - unpriced (close gap): BG1854: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1854 --agent A`.
- Accountable: Darren Benson, who signed its report on 2026-12-12 over fingerprint c9eaf45919cda86c.
- Report: RPT0057.

### BG1878: `test_census.py`'s docstring gives its attribution order as marker, affects, name, reference, but the code checks the name before the declaring unit

- What changed: `test_census.py`'s docstring gives its attribution order as marker, affects, name, reference, but the code checks the name before the declaring unit (1 point).
- Criteria passed:
  - AC1: `test_census.py`'s docstring, its attribution code and the TSD give the same attribution order, and a test pins the order where the name match and the declaring unit disagree Verify: `pytest tools/tests/test_test_census.py`
- Independent review: qa-seat-BG1878 (qa) APPROVE (2026-12-11).
- Known issues:
  - BG1878 (Low): `test_census.py`'s docstring gives its attribution order as marker, affects, name, reference, but the code checks the name before the declaring unit - not-stop-ship, ruled by orchestrator.
  - unpriced (close gap): BG1878: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1878 --agent A`.
- Accountable: Darren Benson, who signed its report on 2026-12-12 over fingerprint c9eaf45919cda86c.
- Report: RPT0057.

### BG1879: the evidence pack refuses a report whose sections cannot be read with the raw exception text, naming no section or row

- What changed: the evidence pack refuses a report whose sections cannot be read with the raw exception text, naming no section or row (2 points).
- Criteria passed:
  - AC1: A committed report whose sections cannot be read is refused naming the section, and the row where there is one, with the exception detail after it Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_evidence_pack_build.py::MalformedReportRefusalTests`
- Independent review: qa-seat-BG1879 (qa) APPROVE (2026-12-11).
- Known issues:
  - BG1879 (Low): the evidence pack refuses a report whose sections cannot be read with the raw exception text, naming no section or row - not-stop-ship, ruled by orchestrator.
  - unpriced (close gap): BG1879: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1879 --agent A`.
- Accountable: Darren Benson, who signed its report on 2026-12-12 over fingerprint c9eaf45919cda86c.
- Report: RPT0057.

### BG1880: init.py seeds the TSD from its template with five {{config.coverage.*}} tokens left unrendered

- What changed: init.py seeds the TSD from its template with five {{config.coverage.*}} tokens left unrendered (1 point).
- Criteria passed:
  - AC1: Given a scratch project, when init seeds `sdlc-studio/tsd.md`, then the file carries no `{{config.` token and states the configured coverage figures Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_init.py::SingletonSeedConfigTokenTests::test_a_seeded_tsd_carries_no_config_token`
- Independent review: qa-seat-BG1880 (qa) APPROVE (2026-12-11).
- Known issues:
  - unpriced (close gap): BG1880: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1880 --agent A`.
- Accountable: Darren Benson, who signed its report on 2026-12-12 over fingerprint c9eaf45919cda86c.
- Report: RPT0057.

### BG1881: reconcile's stale-index-stamp check covers the report index only, though the retro and review indexes carry dated rows too

- What changed: reconcile's stale-index-stamp check covers the report index only, though the retro and review indexes carry dated rows too (1 point).
- Criteria passed:
  - AC1: Given a retro index whose Last Updated predates its newest row date, when reconcile detect runs, then it reports a stale-index-stamp item for the retro index, and apply restamps it Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_reconcile.py::MetaIndexStampTests::test_a_stale_retro_index_stamp_is_reported_and_restamped`
  - AC2: The same holds for the review index Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_reconcile.py::MetaIndexStampTests::test_a_stale_review_index_stamp_is_reported_and_restamped`
- Independent review: qa-seat-BG1881 (qa) APPROVE (2026-12-11).
- Known issues:
  - unpriced (close gap): BG1881: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1881 --agent A`.
- Accountable: Darren Benson, who signed its report on 2026-12-12 over fingerprint c9eaf45919cda86c.
- Report: RPT0057.

### BG1882: `meter_codex` reads a finished run whose outcome still says running as open, so a new run inherits its skip set and reports NOT ATTRIBUTABLE

- What changed: `meter_codex` reads a finished run whose outcome still says running as open, so a new run inherits its skip set and reports NOT ATTRIBUTABLE (2 points).
- Criteria passed:
  - AC1: Given a run state whose outcome is running but which carries `ended_at`, when `meter_codex` judges a missing rollout, then it uses the time now and no inherited skip set, as for no open run Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_meter_codex.py::ReferenceSpentRunTests::test_a_spent_run_still_marked_running_is_not_the_open_run`
- Independent review: qa-seat-BG1882 (qa) APPROVE (2026-12-11).
- Known issues:
  - unpriced (close gap): BG1882: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1882 --agent A`.
- Accountable: Darren Benson, who signed its report on 2026-12-12 over fingerprint c9eaf45919cda86c.
- Report: RPT0057.

### BG1883: `persona_usage` counts any case-insensitive mention of a role word as a reference, so a single-word persona is never reported unused

- What changed: `persona_usage` counts any case-insensitive mention of a role word as a reference, so a single-word persona is never reported unused (1 point).
- Criteria passed:
  - AC1: Given a persona whose name is a common word referenced nowhere by name, when `persona_usage` runs over prose that uses the word in lower case, then the persona is listed unused Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_review_prep_persona_usage.py::RoleWordPersonaTests::test_a_role_word_in_prose_is_not_a_reference`
  - AC2: Given the same persona named as written or linked by its stem path, then it is counted as referenced Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_review_prep_persona_usage.py::RoleWordPersonaTests::test_the_name_as_written_or_a_stem_link_is_a_reference`
- Independent review: qa-seat-BG1883 (qa) APPROVE (2026-12-11).
- Known issues:
  - unpriced (close gap): BG1883: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1883 --agent A`.
- Accountable: Darren Benson, who signed its report on 2026-12-12 over fingerprint c9eaf45919cda86c.
- Report: RPT0057.

### BG1886: A lane whose watchdog has died runs its CLI into SIGPIPE before exec instead of refusing with a LandError

- What changed: A lane whose watchdog has died runs its CLI into SIGPIPE before exec instead of refusing with a LandError (2 points).
- Criteria passed:
  - AC1: Given a watchdog that died after starting, when a lane CLI is run, then either a LandError is raised before `on_start` or the command runs to completion; never rc -13 Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_lane_run.py::WatchdogDeathTests::test_a_dead_watchdog_never_kills_the_child_with_sigpipe`
  - AC2: Given no os.killpg, when a lane CLI is run, then it runs with no watchdog and the command's output is returned Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_lane_run.py::WatchdogDeathTests::test_no_killpg_runs_without_a_watchdog`
- Independent review: qa-seat-BG1886 (qa) APPROVE (2026-12-11).
- Known issues:
  - unpriced (close gap): BG1886: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1886 --agent A`.
- Accountable: Darren Benson, who signed its report on 2026-12-12 over fingerprint c9eaf45919cda86c.
- Report: RPT0057.

### BG1887: The sprint report runs a full live checklist pass on every first derivation and unanchored render, and its waiver bounds are unpinned

- What changed: The sprint report runs a full live checklist pass on every first derivation and unanchored render, and its waiver bounds are unpinned (2 points).
- Criteria passed:
  - AC1: Given a derivation that has built its checklist, when the waivers section is derived, then checklist() is not called a second time Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_sprint_report.py::WaiverChecklistPassTests::test_the_waivers_section_reuses_the_derived_checklist`
  - AC2: Given an anchored page, when it is rendered, then the live checklist is never read Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_sprint_report.py::WaiverChecklistPassTests::test_an_anchored_page_never_reads_the_live_checklist`
  - AC3: Given a waiver dated after the window that answered a row, then it is not listed, and a timestamped waiver on a filed page is replayed Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_sprint_report.py::WaiverChecklistPassTests::test_after_window_bound_and_timestamped_replay`
- Independent review: qa-seat-BG1887 (qa) APPROVE (2026-12-11).
- Known issues:
  - unpriced (close gap): BG1887: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1887 --agent A`.
- Accountable: Darren Benson, who signed its report on 2026-12-12 over fingerprint c9eaf45919cda86c.
- Report: RPT0057.

### BG1888: The lane-run return and the run state's dollar total still token-price a Copilot reading on a shared model id under request billing

- What changed: The lane-run return and the run state's dollar total still token-price a Copilot reading on a shared model id under request billing (2 points).
- Criteria passed:
  - AC1: Given request billing and a Copilot lane run on gpt-6-luna, when sprint lane return prices it, then its `lane_run_cost` carries no token price Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_sprint.py::LaneRunCopilotBillingTests::test_a_copilot_lane_run_on_a_shared_id_is_not_token_priced`
  - AC2: Given the same setting and a run holding a Copilot and a Codex reading on gpt-6-luna, when `run_state.usd` totals it, then only the Codex reading carries a token price Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_run_state.py::UsdHarnessBillingTests::test_mixed_harness_total_is_priced_by_harness`
  - AC3: Given a replayed page, when `copilot_billing` is restored, then the replay prices as the original did Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_report_usd.py::ReportUsdTests::test_replay_restores_copilot_billing`
- Independent review: qa-seat-BG1888 (qa) APPROVE (2026-12-11).
- Known issues:
  - unpriced (close gap): BG1888: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1888 --agent A`.
- Accountable: Darren Benson, who signed its report on 2026-12-12 over fingerprint c9eaf45919cda86c.
- Report: RPT0057.

### BG1889: The retitle's link-definition rewriter rewrites a tab-indented code line and misses definitions inside blockquotes and lists

- What changed: The retitle's link-definition rewriter rewrites a tab-indented code line and misses definitions inside blockquotes and lists (2 points).
- Criteria passed:
  - AC1: Given a tab-indented definition line, when a retitle repoints references, then the line is unchanged Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_retitle_reference_links.py::DefinitionShapeTests::test_a_tab_indented_definition_is_code_and_unchanged`
  - AC2: Given a definition inside a blockquote or a list item, then it is repointed Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_retitle_reference_links.py::DefinitionShapeTests::test_a_definition_in_a_blockquote_or_list_is_repointed`
  - AC3: Given a target followed by a further suffix such as old.md.bak, or an empty label, then nothing is rewritten Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_retitle_reference_links.py::DefinitionShapeTests::test_suffix_and_empty_label_are_not_definitions`
  - AC4: Given a CRLF file, when a reference in it is repointed, then its line endings stay CRLF Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_retitle_reference_links.py::DefinitionShapeTests::test_crlf_endings_are_kept`
- Independent review: qa-seat-BG1889 (qa) APPROVE (2026-12-11).
- Known issues:
  - unpriced (close gap): BG1889: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1889 --agent A`.
- Accountable: Darren Benson, who signed its report on 2026-12-12 over fingerprint c9eaf45919cda86c.
- Report: RPT0057.

### BG1890: lessons revalidate --close appends a dash Status bullet tight under a star or plus list item, which fails markdownlint MD004 and MD032

- What changed: lessons revalidate --close appends a dash Status bullet tight under a star or plus list item, which fails markdownlint MD004 and MD032 (1 point).
- Criteria passed:
  - AC1: Given a lesson body ending in a star or plus item, when it is closed, then the log passes markdownlint MD004 and MD032 Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_lessons_close_ordered_item.py::CloseStatusBulletTests::test_after_a_star_or_plus_item_the_log_lints_clean`
  - AC2: Given a body ending in a nested dash item, then the Status bullet is not attached to the nested list Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_lessons_close_ordered_item.py::CloseStatusBulletTests::test_after_a_nested_item_the_bullet_is_top_level`
- Independent review: qa-seat-BG1890 (qa) APPROVE (2026-12-11).
- Known issues:
  - unpriced (close gap): BG1890: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1890 --agent A`.
- Accountable: Darren Benson, who signed its report on 2026-12-12 over fingerprint c9eaf45919cda86c.
- Report: RPT0057.

### BG1891: gate.py's review-currency carve-out excuses close-owned keys in code fences, list prose and inline fields, and its comment claims a writer that does not exist

- What changed: gate.py's review-currency carve-out excuses close-owned keys in code fences, list prose and inline fields, and its comment claims a writer that does not exist (2 points).
- Criteria passed:
  - AC1: Given a key-shaped line inside a code fence, or list prose opening with a close-owned word, when it changes, then the change counts against review currency Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_gate.py::CloseOwnedKeyTests::test_fenced_or_prose_key_shapes_are_not_excused`
  - AC2: Given a close-owned key line carrying a middle-dot inline field after it, when the field changes, then the change counts Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_gate.py::CloseOwnedKeyTests::test_an_inline_field_after_a_key_is_not_excused`
  - AC3: Each accepted shape (structural prefix, Status direction, Verify alternation, Critiqued suffix) and each refused one (++, xx, table row) is pinned so a mutant of it fails Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_gate.py::CloseOwnedKeyTests::test_each_accepted_and_refused_shape_is_pinned`
- Independent review: qa-seat-BG1891 (qa) APPROVE (2026-12-11); product-seat-BG1891-afd121eee94cfbc0c (product) APPROVE (2026-12-11).
- Known issues: none recorded.
- Accountable: Darren Benson, who signed its report on 2026-12-12 over fingerprint c9eaf45919cda86c.
- Report: RPT0057.

### BG1892: Adding a companion test rebuilds Affects without its notes, and the carry swap misses a ./changelog.d/<unit>.md entry

- What changed: Adding a companion test rebuilds Affects without its notes, and the carry swap misses a ./changelog.d/<unit>.md entry (1 point).
- Criteria passed:
  - AC1: Given an Affects entry with a note beside its path, when a companion test is folded in, then the note is kept and the test appended Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_file_finding.py::CompleteAffectsNotesTests::test_a_companion_test_keeps_the_declared_notes`
  - AC2: Given a carried unit whose Affects names ./changelog.d/<unit>.md, when the carry bug is filed, then its Affects names changelog.d/<bug>.md Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_critic_carry.py::OwnTheFragmentTests::test_a_dot_slash_fragment_is_swapped`
- Independent review: qa-seat-BG1892 (qa) APPROVE (2026-12-11).
- Known issues:
  - unpriced (close gap): BG1892: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1892 --agent A`.
- Accountable: Darren Benson, who signed its report on 2026-12-12 over fingerprint c9eaf45919cda86c.
- Report: RPT0057.

### BG1893: `find_data_header` files a workflow row in the wrong table when the status column is aliased through `conventions.status_column`

- What changed: `find_data_header` files a workflow row in the wrong table when the status column is aliased through `conventions.status_column` (1 point).
- Criteria passed:
  - AC1: Given a workflow index whose Active table names its status column by a declared alias, when a workflow row is added, then it lands in the Active table Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_sdlc_md.py::FindDataHeaderAliasTests::test_an_aliased_status_column_is_preferred`
  - AC2: Given a header cell that merely contains the word status (such as Status note), then it is not taken as the status column Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_sdlc_md.py::FindDataHeaderAliasTests::test_a_substring_status_header_is_not_the_status_column`
- Independent review: qa-seat-BG1893 (qa) APPROVE (2026-12-11).
- Known issues:
  - unpriced (close gap): BG1893: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1893 --agent A`.
- Accountable: Darren Benson, who signed its report on 2026-12-12 over fingerprint c9eaf45919cda86c.
- Report: RPT0057.

### BG1894: A Verify-selector write-guard test fails when pytest runs from the scripts directory because it passes . as the repository root

- What changed: A Verify-selector write-guard test fails when pytest runs from the scripts directory because it passes . as the repository root (1 point).
- Criteria passed:
  - AC1: The selector write-guard tests pass when pytest runs from the scripts directory and from the repository root Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_file_finding.py::VerifySelectorWriteGuardTests::test_one_reader_answers_which_file_a_selector_targets`
- Independent review: qa-seat-BG1894 (qa) APPROVE (2026-12-11).
- Known issues:
  - unpriced (close gap): BG1894: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1894 --agent A`.
- Accountable: Darren Benson, who signed its report on 2026-12-12 over fingerprint c9eaf45919cda86c.
- Report: RPT0057.

### BG1895: reconcile holds an epic Deps cell that differs from the derived value only in spelling, so a cell an older apply wrote dashless warns every run with no repair

- What changed: reconcile holds an epic Deps cell that differs from the derived value only in spelling, so a cell an older apply wrote dashless warns every run with no repair (1 point).
- Criteria passed:
  - AC1: Given a Deps cell equal to the derived value up to id spelling, when reconcile apply runs, then the cell is rewritten in the derived spelling and no warning is printed Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_reconcile.py::EpicDepsSpellingTests::test_a_spelling_only_difference_is_rewritten`
  - AC2: Given a Deps cell naming a different dependency set, then it is still held Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_reconcile.py::EpicDepsSpellingTests::test_a_different_dependency_set_is_held`
  - AC3: The two surviving `_spell_dep_key` mutants are killed and its docstring and `_spell_epic_deps`'s no longer say every key returns to its file's spelling Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_reconcile.py::EpicDepsSpellingTests::test_spell_dep_key_mutants_are_killed`
- Independent review: qa-seat-BG1895 (qa) APPROVE (2026-12-11).
- Known issues:
  - unpriced (close gap): BG1895: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1895 --agent A`.
- Accountable: Darren Benson, who signed its report on 2026-12-12 over fingerprint c9eaf45919cda86c.
- Report: RPT0057.

### BG1896: `verify_ac`'s grep verb reads -- as the pattern and an unknown flag such as -n as the pattern, so a criterion can pass by matching the flag text

- What changed: `verify_ac`'s grep verb reads -- as the pattern and an unknown flag such as -n as the pattern, so a criterion can pass by matching the flag text (1 point).
- Criteria passed:
  - AC1: Given grep -- -x file, when the verb runs, then -x is the pattern Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_verify_ac_grep_flags.py::GrepEndOfFlagsTests::test_double_dash_ends_the_flags`
  - AC2: Given grep -n PATTERN file where PATTERN is absent from the file, then the criterion fails rather than matching -n Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_verify_ac_grep_flags.py::GrepEndOfFlagsTests::test_an_unknown_flag_is_never_the_pattern`
- Independent review: qa-seat-BG1896 (qa) APPROVE (2026-12-11).
- Known issues:
  - unpriced (close gap): BG1896: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1896 --agent A`.
- Accountable: Darren Benson, who signed its report on 2026-12-12 over fingerprint c9eaf45919cda86c.
- Report: RPT0057.

### BG1897: `check_links`' help-page pass skips titled and reference-style links and does not read help subdirectories

- What changed: `check_links`' help-page pass skips titled and reference-style links and does not read help subdirectories (1 point).
- Criteria passed:
  - AC1: Given a help page with a titled link or a reference-style definition to a missing file, when `check_links` runs, then it fails naming the link Verify: `pytest tools/tests/test_check_links.py::HelpPageLinkTests::test_titled_and_reference_links_are_checked`
  - AC2: Given a broken link in a page under a help subdirectory, then it fails Verify: `pytest tools/tests/test_check_links.py::HelpPageLinkTests::test_help_subdirectories_are_read`
  - AC3: Given --staged, the help pass reads the staged tree and prints its success wording Verify: `pytest tools/tests/test_check_links.py::HelpPageLinkTests::test_staged_help_pass_and_wording`
- Independent review: qa-seat-BG1897 (qa) APPROVE (2026-12-11).
- Known issues:
  - unpriced (close gap): BG1897: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1897 --agent A`.
- Accountable: Darren Benson, who signed its report on 2026-12-12 over fingerprint c9eaf45919cda86c.
- Report: RPT0057.

### BG1898: reference-config, `repo_writes` and help/status.md name readers and commands their code does not

- What changed: reference-config, `repo_writes` and help/status.md name readers and commands their code does not (1 point).
- Criteria passed:
  - AC3: The sample brief line in help/status.md is one status.py --brief can print Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_status_brief.py::BriefDocSampleTests::test_the_help_sample_is_reachable`
- Criteria not ticked: AC1, AC2.
- Independent review: qa-seat-BG1898 (qa) APPROVE (2026-12-11).
- Known issues:
  - unpriced (close gap): BG1898: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1898 --agent A`.
- Accountable: Darren Benson, who signed its report on 2026-12-12 over fingerprint c9eaf45919cda86c.
- Report: RPT0057.

### BG1899: Four Run A fixes leave surviving mutants: `brief_line` fields, footprint agreement, the signer check and a borrowed criterion expression

- What changed: Four Run A fixes leave surviving mutants: `brief_line` fields, footprint agreement, the signer check and a borrowed criterion expression (2 points).
- Criteria passed:
  - AC1: BG0977: each `brief_line` field (review count, reviews segment, epics and stories percentages, story total) is pinned so its mutant fails Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_status_brief.py::BriefLineFieldTests::test_each_brief_line_field_is_pinned`
  - AC2: BG1276: the footprint agreement test fails for a counter that splits Affects on semicolons Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_engagement_floor.py::FootprintAgreementMutantTests::test_a_semicolon_splitting_counter_disagrees`
  - AC3: BG1466: the signer-in-record mutant is killed even when the figure equals the signature's value Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_sprint_report.py::SignerNeverInRecordTests::test_the_signer_never_reaches_the_record`
  - AC4: BG0984: a criterion edited to match another criterion's existing expression is restamped, not kept with its stale date and Evidence Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_verify_restamp_on_changed_expression.py::RestampTests::test_an_expression_borrowed_from_another_criterion_is_restamped`
- Independent review: qa-seat-BG1899 (qa) APPROVE (2026-12-11).
- Known issues:
  - unpriced (close gap): BG1899: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1899 --agent A`.
- Accountable: Darren Benson, who signed its report on 2026-12-12 over fingerprint c9eaf45919cda86c.
- Report: RPT0057.

### BG1901: `sprint_report`: usd['`harness_rule`'] holds the harness-billing mark while the `harness_rule` parameter beside it is the older wording rule, and the BG1319 changelog omits that a mixed-harness run keeps the old pricing

- What changed: `sprint_report`: usd['`harness_rule`'] holds the harness-billing mark while the `harness_rule` parameter beside it is the older wording rule, and the BG1319 changelog omits that a mixed-harness run keeps the old pricing (1 point).
- Criteria passed:
  - AC1: The usd dict names the harness-billing mark by a key distinct from the wording rule's parameter Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_report_usd.py::HarnessBillingKeyNameTests`
- Criteria not ticked: AC2.
- Independent review: qa-seat-BG1901 (qa) APPROVE (2026-12-11).
- Known issues:
  - unpriced (close gap): BG1901: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1901 --agent A`.
- Accountable: Darren Benson, who signed its report on 2026-12-12 over fingerprint c9eaf45919cda86c.
- Report: RPT0057.

### BG1902: `sprint_report` `_stamp_harness`: the legacy baseline, the countless-stamp filter and the page's windowed stamps are unpinned (three surviving mutants)

- What changed: `sprint_report` `_stamp_harness`: the legacy baseline, the countless-stamp filter and the page's windowed stamps are unpinned (three surviving mutants) (1 point).
- Criteria passed:
  - AC1: Each of the three branches has a test that fails when the branch is mutated Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_stamp_harness_branches.py::StampHarnessBranchTests`
- Independent review: qa-seat-BG1902 (qa) APPROVE (2026-12-11).
- Known issues:
  - unpriced (close gap): BG1902: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1902 --agent A`.
- Accountable: Darren Benson, who signed its report on 2026-12-12 over fingerprint c9eaf45919cda86c.
- Report: RPT0057.

### BG1904: The token meter reads a frozen transcript from the repository's own project folder when the run is driven from a session started elsewhere, so every run's spend reads zero with no warning

- What changed: The token meter reads a frozen transcript from the repository's own project folder when the run is driven from a session started elsewhere, so every run's spend reads zero with no warning (5 points).
- Criteria passed:
  - AC1: Given the repository's own project folder holds only a transcript last written before the run opened, and another folder in the store holds a transcript written since the run opened that records work under this repository's root, when a stamp is taken, then its source is the live transcript and its count grows as that transcript grows. Fails on: a stamp naming the frozen transcript Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_meter_session_resolution.py::LiveSessionTests::test_a_frozen_own_folder_transcript_yields_to_the_live_one`
  - AC2: Given no live transcript can be identified (the only candidate was last written before the run opened and `SDLC_STUDIO_TRANSCRIPTS` is unset), when a stamp is taken and the run is planned or closed, then the stamp is recorded as unmeasured, the command prints a warning naming `SDLC_STUDIO_TRANSCRIPTS`, and the report's cost reads NOT MEASURED rather than zero. Fails on: a flat count from the frozen file, or a zero spend Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_meter_session_resolution.py::LiveSessionTests::test_no_live_transcript_is_unmeasured_and_warns`
  - AC3: Given a run whose baseline stamp names one transcript and whose closing stamp names another, when the run's spend is computed, then it is priced from the closing transcript's records inside the run's window, not by subtracting counts taken from two files. Fails on: a negative, zero or cross-file difference Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_meter_session_resolution.py::LiveSessionTests::test_a_cross_source_run_is_priced_from_its_window`
  - AC4: Given the same frozen and live transcripts as the first criterion, when `sprint cost --anatomy` runs with no --transcripts, then it reads the live session. Fails on: reading the frozen session Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_meter_session_resolution.py::LiveSessionTests::test_cost_anatomy_reads_the_live_session`
- Independent review: qa-seat-BG1904 (qa) APPROVE (2026-12-11).
- Known issues:
  - unpriced (close gap): BG1904: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1904 --agent A`.
- Accountable: Darren Benson, who signed its report on 2026-12-12 over fingerprint c9eaf45919cda86c.
- Report: RPT0057.

### US1438: Record and show a corrected spend for a sealed run without touching its signed report

- What changed: Record and show a corrected spend for a sealed run without touching its signed report (3 points).
- Criteria passed:
  - AC1: Given a closed, signed run, when `sprint.py spend-correction record --run <id> --usd <dollars> --priced <tokens> --basis <text> --reason <text>` runs, then one correction row naming the run, both figures, the basis, the reason, the author and the UTC time is appended to the tracked ledger, and the run's report markdown, report JSON, run archive and signature are byte-for-byte unchanged and the signature still verifies. Fails on: any byte of a sealed file changing, or no ledger row Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_spend_correction.py::SpendCorrectionTests::test_record_appends_and_leaves_sealed_files_unchanged`
  - AC2: Given an open run, an unknown run id, a negative or non-numeric figure, or an empty basis or reason, when record runs, then it exits 2 naming the fault and writes nothing. Fails on: a row written, or exit 0 Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_spend_correction.py::SpendCorrectionTests::test_record_refuses_bad_input_and_writes_nothing`
  - AC3: Given a run with two recorded corrections, when `sprint.py spend-correction show --run <id>` runs (text and --format json), then it prints the run's original recorded spend, the later correction as current with its basis, reason and date, and the earlier one as superseded, and both rows stay in the ledger. Fails on: a lost row, or the earlier figure shown as current Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_spend_correction.py::SpendCorrectionTests::test_show_prints_current_and_superseded_corrections`
- Independent review: qa-seat-US1438 (qa) APPROVE (2026-12-11).
- Known issues:
  - unpriced (close gap): US1438: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units US1438 --agent A`.
- Accountable: Darren Benson, who signed its report on 2026-12-12 over fingerprint c9eaf45919cda86c.
- Report: RPT0057.

### BG1906: `test_status_brief.py` defines a test class after its main guard, so main is red on the repo-hygiene guard check

- What changed: `test_status_brief.py` defines a test class after its main guard, so main is red on the repo-hygiene guard check (1 point).
- Criteria passed:
  - AC1: The main guard in `test_status_brief.py` is the last statement and the repo-hygiene guard check passes Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_repo_hygiene.py::GuardAtEofTests::test_every_main_guard_is_the_last_statement`
- Independent review: qa-seat-BG1906 (qa) APPROVE (2026-12-11).
- Known issues:
  - unpriced (close gap): BG1906: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1906 --agent A`.
- Accountable: Darren Benson, who signed its report on 2026-12-12 over fingerprint c9eaf45919cda86c.
- Report: RPT0057.

### BG1907: `run_state.py` hand-rolls the UTC stamp pattern, so main is red on the one-stamp-reader telemetry check

- What changed: `run_state.py` hand-rolls the UTC stamp pattern, so main is red on the one-stamp-reader telemetry check (1 point).
- Criteria passed:
  - AC1: `run_state.py` carries no literal copy of the UTC stamp pattern and the one-stamp-reader check passes Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_telemetry.py::OneStampReaderTests::test_no_module_hand_rolls_the_pattern`
- Independent review: qa-seat-BG1907 (qa) APPROVE (2026-12-11).
- Known issues:
  - unpriced (close gap): BG1907: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1907 --agent A`.
- Accountable: Darren Benson, who signed its report on 2026-12-12 over fingerprint c9eaf45919cda86c.
- Report: RPT0057.

### BG1908: init.py reads a config key the census cannot resolve, so main is red on the config-keys-read check

- What changed: init.py reads a config key the census cannot resolve, so main is red on the config-keys-read check (1 point).
- Criteria passed:
  - AC1: every config read in init.py resolves to a named key and the config-keys-read census passes Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_lean_config_keys_read.py::ConfigKeysReadTests::test_a_key_the_code_reads_must_be_in_the_reference_and_the_defaults`
  - AC2: the TSD seeded by init still has each config-token token the shipped template carries filled from config, and an unknown token is left unfilled Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_init.py -k config_token`
- Independent review: qa-seat-BG1908 (qa) APPROVE (2026-12-11).
- Known issues:
  - unpriced (close gap): BG1908: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1908 --agent A`.
- Accountable: Darren Benson, who signed its report on 2026-12-12 over fingerprint c9eaf45919cda86c.
- Report: RPT0057.

### BG1909: The TRD storage table does not list the spend-corrections ledger, so main is red on the committed-records check

- What changed: The TRD storage table does not list the spend-corrections ledger, so main is red on the committed-records check (1 point).
- Criteria passed:
  - AC1: the TRD Storage Strategy table lists the spend-corrections ledger with its writer and the committed-records check passes Verify: `pytest tools/tests/test_lean_trd_refresh.py::TrdStorageTests::test_every_committed_record_is_listed`
- Independent review: qa-seat-BG1909 (qa) APPROVE (2026-12-11).
- Known issues:
  - unpriced (close gap): BG1909: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1909 --agent A`.
- Accountable: Darren Benson, who signed its report on 2026-12-12 over fingerprint c9eaf45919cda86c.
- Report: RPT0057.

### BG1911: `test_stamp_harness_branches.py` binds another module's test class, so main is red on the double-run check

- What changed: `test_stamp_harness_branches.py` binds another module's test class, so main is red on the double-run check (1 point).
- Criteria passed:
  - AC1: no test module binds another module's test class and the double-run check passes, with StampHarnessBranchTests still green Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_test_hygiene.py::DoubleRunByImportTests::test_the_skill_s_tests_bind_no_test_class_from_another_module`
- Independent review: qa-seat-BG1911 (qa) APPROVE (2026-12-11).
- Known issues:
  - unpriced (close gap): BG1911: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1911 --agent A`.
- Accountable: Darren Benson, who signed its report on 2026-12-12 over fingerprint c9eaf45919cda86c.
- Report: RPT0057.

### BG1947: `test_solution_review_record` expects config.get's once-per-process warning, so it fails when an earlier test in its process already printed it

- What changed: `test_solution_review_record` expects config.get's once-per-process warning, so it fails when an earlier test in its process already printed it (1 point).
- Criteria passed: none ticked.
- Criteria not ticked: AC1.
- Independent review: Sam Eriksson (qa) APPROVE (2026-12-12).
- Known issues:
  - unpriced (close gap): BG1947: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1947 --agent A`.
- Accountable: Darren Benson, who signed its report on 2026-12-13 over fingerprint ce862a46bcccb981.
- Report: RPT0058.

### BG1753: A high-risk unit goes Fixed on one seat's round-two APPROVE after the second seat's REJECT

- What changed: A high-risk unit goes Fixed on one seat's round-two APPROVE after the second seat's REJECT (5 points).
- Criteria passed:
  - AC1: A high-risk unit whose qa seat approved round one and whose engineering seat rejected it: after the repair, the engineering seat's round-two APPROVE through `lane accept` is held and the unit is not moved to Fixed, because the qa seat's standing APPROVE judged the diff before the repair. Fails on: the unit moving to Fixed on one seat's round-two APPROVE Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_second_seat.py::RepairRoundTakesBothSeatsTests::test_one_seats_round_two_approve_after_a_repair_is_held`
  - AC2: The qa seat's round-two verdict on the same repaired diff then shares the held round, is not refused at the review cap, and its APPROVE moves the unit to Fixed. Fails on: `lane accept` refusing the qa seat's round-two verdict at the cap Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_second_seat.py::RepairRoundTakesBothSeatsTests::test_the_other_seats_round_two_verdict_shares_the_round_and_moves_the_unit`
  - AC3: A high-risk unit both seats approve at round one, with no REJECT between, still moves to Fixed on the second APPROVE, as today. Fails on: the fix holding a unit no repair touched Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_second_seat.py::RepairRoundTakesBothSeatsTests::test_two_round_one_approves_with_no_repair_still_move_the_unit`
  - AC4: A high-risk unit's repair land briefs every seat that judged the delivery before the REJECT, not only the rejecting seat, so the seat whose APPROVE predates the repair is asked to judge the repaired diff (decision D0711). Fails on: `lane land` writing only the rejecting seat's brief after a repair Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_second_seat.py::RepairRoundTakesBothSeatsTests::test_a_repair_land_briefs_every_seat`
- Criteria not ticked: AC5.
- Independent review: qa-seat-BG1753 (qa) APPROVE (2026-12-12); engineering-seat-BG1753-a7265b4ef31f60d13 (engineering) APPROVE (2026-12-12).
- Known issues: none recorded.
- Accountable: Darren Benson, who signed its report on 2026-12-13 over fingerprint ce862a46bcccb981.
- Report: RPT0058.

### BG1885: critic's carried-finding filter reads a CRC32, an id named in passing or a Fixed bug as a filing, so an unfiled pre-existing item loses its criterion

- What changed: critic's carried-finding filter reads a CRC32, an id named in passing or a Fixed bug as a filing, so an unfiled pre-existing item loses its criterion (2 points).
- Criteria passed:
  - AC1: Given a pre-existing item whose text contains CRC32 and no bug id, when `carried_split` runs, then the item is a finding Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_critic_carry.py::FiledIdTests::test_a_crc32_is_not_a_filing`
  - AC2: Given a pre-existing item that names an id in passing or cites a Fixed bug, then the item is a finding Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_critic_carry.py::FiledIdTests::test_an_in_passing_or_fixed_id_is_not_a_filing`
  - AC3: Given a pre-existing item citing an open bug, then it is still set apart as filed Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_critic_carry.py::FiledIdTests::test_an_open_bug_citation_is_a_filing`
- Independent review: qa-seat-BG1885 (qa) APPROVE (2026-12-13).
- Known issues:
  - BG1910 (Low): BG1885 did not converge in review: round 2 REJECT findings - deferred, ruled by Claude (orchestrator).
  - unpriced (close gap): BG1885: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1885 --agent A`.
- Accountable: Darren Benson, who signed its report on 2026-12-13 over fingerprint ce862a46bcccb981.
- Report: RPT0058.

### BG1910: BG1885 did not converge in review: round 2 REJECT findings

- What changed: BG1885 did not converge in review: round 2 REJECT findings (2 points).
- Criteria passed:
  - AC2: BG1885 AC1 still passes: Given a pre-existing item whose text contains CRC32 and no bug id, when `carried_split` runs, then the item is a finding Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_critic_carry.py::FiledIdTests::test_a_crc32_is_not_a_filing`
  - AC3: BG1885 AC2 still passes: Given a pre-existing item that names an id in passing or cites a Fixed bug, then the item is a finding Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_critic_carry.py::FiledIdTests::test_an_in_passing_or_fixed_id_is_not_a_filing`
  - AC4: BG1885 AC3 still passes: Given a pre-existing item citing an open bug, then it is still set apart as filed Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_critic_carry.py::FiledIdTests::test_an_open_bug_citation_is_a_filing`
- Criteria not ticked: AC1.
- Independent review: qa-seat-BG1910 (qa) APPROVE (2026-12-13).
- Known issues:
  - BG1910 (Low): BG1885 did not converge in review: round 2 REJECT findings - deferred, ruled by Claude (orchestrator).
  - unpriced (close gap): BG1910: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1910 --agent A`.
- Accountable: Darren Benson, who signed its report on 2026-12-13 over fingerprint ce862a46bcccb981.
- Report: RPT0058.

### BG1928: Two mutants survive in `critic.round_refusal` (the standing set) and `_standing_parallel` (more than one seat against at least one)

- What changed: Two mutants survive in `critic.round_refusal` (the standing set) and `_standing_parallel` (more than one seat against at least one) (1 point).
- Criteria passed:
  - AC1: A reviewer other than the one whose REJECT stands is refused when the REJECT is in an earlier round of the delivery Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_critic_record_past_the_cap.py::StandingRejectTests::test_a_standing_reject_from_an_earlier_round_refuses_a_stranger`
  - AC2: A round with a REJECT from one seat only is not a standing parallel round Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_critic_record_past_the_cap.py::StandingRejectTests::test_one_seat_is_not_a_parallel_round`
- Independent review: qa-seat-BG1928 (qa) APPROVE (2026-12-13).
- Known issues:
  - unpriced (close gap): BG1928: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1928 --agent A`.
- Accountable: Darren Benson, who signed its report on 2026-12-13 over fingerprint ce862a46bcccb981.
- Report: RPT0058.

### BG1884: lessons add --global refuses any lesson whose own text contains a literal double brace, and nothing documents it

- What changed: lessons add --global refuses any lesson whose own text contains a literal double brace, and nothing documents it (1 point).
- Criteria passed:
  - AC1: Given a lesson body quoting template syntax in a code span, when lessons add --global runs, then the lesson is written Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_lessons_placeholders.py::QuotedTemplateSyntaxTests::test_add_global_accepts_quoted_template_syntax`
  - AC2: Given a lesson carrying one of the template's own unfilled section placeholders, then it is still refused Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_lessons_placeholders.py::QuotedTemplateSyntaxTests::test_add_global_refuses_a_template_section_placeholder`
- Independent review: qa-seat-BG1884 (qa) APPROVE (2026-12-13).
- Known issues:
  - BG1905 (Low): BG1884 did not converge in review: round 2 REJECT findings - deferred, ruled by Claude (orchestrator).
  - unpriced (close gap): BG1884: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1884 --agent A`.
- Accountable: Darren Benson, who signed its report on 2026-12-13 over fingerprint ce862a46bcccb981.
- Report: RPT0058.

### BG1905: BG1884 did not converge in review: round 2 REJECT findings

- What changed: BG1884 did not converge in review: round 2 REJECT findings (1 point).
- Criteria passed:
  - AC3: BG1884 AC1 still passes: Given a lesson body quoting template syntax in a code span, when lessons add --global runs, then the lesson is written Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_lessons_placeholders.py::QuotedTemplateSyntaxTests::test_add_global_accepts_quoted_template_syntax`
  - AC4: BG1884 AC2 still passes: Given a lesson carrying one of the template's own unfilled section placeholders, then it is still refused Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_lessons_placeholders.py::QuotedTemplateSyntaxTests::test_add_global_refuses_a_template_section_placeholder`
- Criteria not ticked: AC1, AC2.
- Independent review: qa-seat-BG1905 (qa) APPROVE (2026-12-13).
- Known issues:
  - BG1905 (Low): BG1884 did not converge in review: round 2 REJECT findings - deferred, ruled by Claude (orchestrator).
  - unpriced (close gap): BG1905: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1905 --agent A`.
- Accountable: Darren Benson, who signed its report on 2026-12-13 over fingerprint ce862a46bcccb981.
- Report: RPT0058.

### BG1922: `lessons revalidate --close` writes a dash Status after a star log's nested star item and a tight bullet after a body ending in `* * *`

- What changed: `lessons revalidate --close` writes a dash Status after a star log's nested star item and a tight bullet after a body ending in `* * *` (1 point).
- Criteria passed:
  - AC1: A star log ending in a nested star item gets a star Status bullet that passes MD004 and MD032 Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_lessons_close_ordered_item.py::StarLogEdgeTests::test_a_nested_star_item_keeps_the_star_marker`
  - AC2: A body ending in `* * *` gets a blank line before the Status bullet Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_lessons_close_ordered_item.py::StarLogEdgeTests::test_a_thematic_break_is_not_a_list_item`
- Independent review: qa-seat-BG1922 (qa) APPROVE (2026-12-12).
- Known issues:
  - unpriced (close gap): BG1922: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1922 --agent A`.
- Accountable: Darren Benson, who signed its report on 2026-12-13 over fingerprint ce862a46bcccb981.
- Report: RPT0058.

### BG1943: `review_effort_not_applied` counts every run's review records, not the run's own

- What changed: `review_effort_not_applied` counts every run's review records, not the run's own (1 point).
- Criteria passed:
  - AC1: A stamped review record of another run does not mark a unit as asked in this run Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_sprint_report.py::ReviewEffortRunScopeTests::test_another_runs_record_is_not_asked_here`
  - AC2: `sprint drive` writes a review record that the report reads, with a test, and the `_dispatch_effort` docstring covers reviewers Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_sprint_report.py::ReviewEffortRunScopeTests::test_drive_records_the_review_effort_it_carried`
- Independent review: qa-seat-BG1943 (qa) APPROVE (2026-12-13).
- Known issues:
  - unpriced (close gap): BG1943: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1943 --agent A`.
- Accountable: Darren Benson, who signed its report on 2026-12-13 over fingerprint ce862a46bcccb981.
- Report: RPT0058.

### BG1912: A story reaches Done through Blocked, Planned or In Progress without ever being asked the Definition of Ready

- What changed: A story reaches Done through Blocked, Planned or In Progress without ever being asked the Definition of Ready (2 points).
- Criteria passed:
  - AC1: A story moved Draft to Blocked to Ready, Draft to Planned to Done, or Draft to In Progress to Done with no Affects or no Points is refused (or warned under the judgement mode) exactly as Draft to Done is Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_transition.py::NeverReadyRouteTests::test_a_story_cannot_reach_done_through_blocked_planned_or_in_progress_unready`
  - AC2: A story that met the Definition of Ready on its way to Ready is not refused again at Done Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_transition.py::NeverReadyRouteTests::test_a_story_that_met_the_bar_at_ready_is_not_asked_again_at_done`
- Criteria not ticked: AC3.
- Independent review: qa-seat-BG1912 (qa) APPROVE (2026-12-12).
- Known issues:
  - unpriced (close gap): BG1912: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1912 --agent A`.
- Accountable: Darren Benson, who signed its report on 2026-12-13 over fingerprint ce862a46bcccb981.
- Report: RPT0058.

### BG1913: The finding filer and `triage_noise` find the index data header without the project's status aliases, and `artifact.py` keeps a duplicate row appender

- What changed: The finding filer and `triage_noise` find the index data header without the project's status aliases, and `artifact.py` keeps a duplicate row appender (2 points).
- Criteria passed:
  - AC1: Every `find_data_header` call in `file_finding.py` and `triage_noise.py` passes the project's status aliases, so an aliased status column picks the same table in every creator Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_file_finding.py::AliasedStatusColumnIndexTests::test_the_filer_appends_to_the_table_an_alias_names`
  - AC2: There is one row appender: `artifact._append_index_row` and `file_finding.append_index_row` no longer duplicate each other Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_artifact.py::OneIndexAppenderTests::test_artifact_and_filer_share_one_row_appender`
  - AC3: The `new_batch` appender and the `meta_new` alias write each have a test that fails when the alias is dropped Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_artifact.py::AliasedStatusColumnIndexTests::test_batch_and_meta_new_write_into_the_aliased_table`
- Independent review: qa-seat-BG1913 (qa) APPROVE (2026-12-12).
- Known issues:
  - unpriced (close gap): BG1913: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1913 --agent A`.
- Accountable: Darren Benson, who signed its report on 2026-12-13 over fingerprint ce862a46bcccb981.
- Report: RPT0058.

### BG1914: `row_from_header` fills only an exact `status` header, so an aliased State column gets `--` instead of the created status

- What changed: `row_from_header` fills only an exact `status` header, so an aliased State column gets `--` instead of the created status (1 point).
- Criteria passed:
  - AC1: `row_from_header` writes the created status into a header that is one of the project's status aliases Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_sdlc_md.py::RowFromHeaderTests::test_an_aliased_status_column_gets_the_created_status`
  - AC2: An exact `Status` header still fills as before, and an unrelated column named like an alias in another table does not Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_sdlc_md.py::RowFromHeaderTests::test_an_exact_status_header_still_fills`
- Independent review: qa-seat-BG1914 (qa) APPROVE (2026-12-12).
- Known issues:
  - unpriced (close gap): BG1914: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1914 --agent A`.
- Accountable: Darren Benson, who signed its report on 2026-12-13 over fingerprint ce862a46bcccb981.
- Report: RPT0058.

### BG1915: The commit gate's test selection does not choose `tools/tests/test_test_census.py` when a test module changes, so a wall-clock violation lands and main goes red

- What changed: The commit gate's test selection does not choose `tools/tests/test_test_census.py` when a test module changes, so a wall-clock violation lands and main goes red (2 points).
- Criteria passed:
  - AC1: A commit that changes any module under the suite directories selects `tools/tests/test_test_census.py` Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_gate_selection_reaches_loaders.py::CensusSweepSelectionTests::test_a_changed_test_module_selects_the_wall_clock_census`
  - AC2: The census module's selection header records its measured seconds, and the commit lane still stays inside its time budget Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_gate_selection_reaches_loaders.py::CensusSweepSelectionTests::test_the_census_sweep_header_records_its_seconds`
  - AC3: US1167 AC3 and its test are narrowed to D0712: test_test_census.py's RealRepoTests and the whole module are never marked as a sweep, while the cheap census class may be, and US1167 carries a revision row citing D0712 and BG1915. Fails on: the sweep test still refusing any marker under test_test_census.py, or passing with RealRepoTests marked Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_sweep_selection.py::SweepSelectionTests::test_the_repositorys_sweeps_are_marked_and_fit_the_budget`
- Independent review: qa-seat-BG1915 (qa) APPROVE (2026-12-12); engineering-seat-BG1915-a8040b8f (engineering) APPROVE (2026-12-12).
- Known issues:
  - unpriced (close gap): BG1915: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1915 --agent A`.
- Accountable: Darren Benson, who signed its report on 2026-12-13 over fingerprint ce862a46bcccb981.
- Report: RPT0058.

### BG1916: `seed_text` is called without the project root by the upgrade seed and the agents stage, and its docstring names the wrong callers

- What changed: `seed_text` is called without the project root by the upgrade seed and the agents stage, and its docstring names the wrong callers (1 point).
- Criteria passed:
  - AC1: Every `seed_text` call site that has a project root passes it, or the docstring names the paths that do not and why Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_init.py::SeedTextRootTests::test_every_seed_path_resolves_a_config_token`
  - AC2: A test seeds a template carrying a config token through `_seeded` and through the upgrade seed and fails if the token stays unresolved Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_init.py::SeedTextRootTests::test_the_seeded_root_argument_is_used`
- Independent review: Sam Eriksson (qa) APPROVE (2026-12-12).
- Known issues:
  - unpriced (close gap): BG1916: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1916 --agent A`.
- Accountable: Darren Benson, who signed its report on 2026-12-13 over fingerprint ce862a46bcccb981.
- Report: RPT0058.

### BG1917: `sdlc_md.atomic_write` writes through the platform's default newline, so Windows turns CRLF text into CR CR LF

- What changed: `sdlc_md.atomic_write` writes through the platform's default newline, so Windows turns CRLF text into CR CR LF (1 point).
- Criteria passed:
  - AC1: `atomic_write` writes the given text byte for byte on every platform, CRLF included Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_sdlc_md.py::AtomicWriteNewlineTests::test_crlf_text_is_written_unchanged`
  - AC2: Text with no carriage returns is written byte for byte, with no carriage returns added Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_sdlc_md.py::AtomicWriteNewlineTests::test_lf_text_is_written_unchanged`
- Independent review: qa-seat-BG1917 (qa) APPROVE (2026-12-12).
- Known issues:
  - unpriced (close gap): BG1917: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1917 --agent A`.
- Accountable: Darren Benson, who signed its report on 2026-12-13 over fingerprint ce862a46bcccb981.
- Report: RPT0058.

### BG1918: `link_refs` container handling leaves tab-after-marker forms unpinned and does not repoint a definition after a marker, spaces and a tab

- What changed: `link_refs` container handling leaves tab-after-marker forms unpinned and does not repoint a definition after a marker, spaces and a tab (1 point).
- Criteria passed:
  - AC1: A definition after a marker, one or two spaces and a tab is repointed by a retitle, and a dash-tab-two-spaces line is left alone as code Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_retitle_refs.py::TabContainerDefinitionTests::test_marker_spaces_tab_definition_is_repointed`
  - AC2: A dash-tab-one-space definition is repointed, with a test that fails when the tab is dropped from the `(?=[ \t])` lookahead that ends a list marker in `_CONTAINER` Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_retitle_refs.py::TabContainerDefinitionTests::test_dash_tab_forms_are_pinned`
- Independent review: qa-seat-BG1918 (qa) APPROVE (2026-12-12).
- Known issues:
  - unpriced (close gap): BG1918: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1918 --agent A`.
- Accountable: Darren Benson, who signed its report on 2026-12-13 over fingerprint ce862a46bcccb981.
- Report: RPT0058.

### BG1919: The Dollar cost and Dollars per point rows leave `claude -p` lane-run spend unpriced over stamps that hold their subagents

- What changed: The Dollar cost and Dollars per point rows leave `claude -p` lane-run spend unpriced over stamps that hold their subagents (2 points).
- Criteria passed:
  - AC1: Over a run whose readings hold their subagents, the Dollar cost row prices the lane-run totals the Tokens row adds, or names them as unpriced with their token count Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_sprint_report.py::LaneRunDollarRowTests::test_the_dollar_row_reaches_the_lane_runs_the_tokens_row_adds`
  - AC3: The checklist lane-run clause and the retro's tagged sentence each have a test that fails when the clause is removed Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_sprint_report.py::LaneRunDollarRowTests::test_the_checklist_and_retro_lane_run_clauses_are_pinned`
- Criteria not ticked: AC2.
- Independent review: qa-seat-BG1919 (qa) APPROVE (2026-12-13).
- Known issues:
  - unpriced (close gap): BG1919: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1919 --agent A`.
- Accountable: Darren Benson, who signed its report on 2026-12-13 over fingerprint ce862a46bcccb981.
- Report: RPT0058.

### BG1920: `check_links` reads a definition from the raw line unpinned and still skips angle-bracket and escaped-quote titled links

- What changed: `check_links` reads a definition from the raw line unpinned and still skips angle-bracket and escaped-quote titled links (1 point).
- Criteria passed:
  - AC1: A definition whose label holds a code span is checked, and a test fails if the definition is read from the blanked line Verify: `pytest tools/tests/test_check_links.py::HelpPassFormsTests::test_a_code_span_label_definition_is_checked`
  - AC2: An angle-bracket target and an escaped-quote titled link are checked, or the test docstring names only the forms read Verify: `pytest tools/tests/test_check_links.py::HelpPassFormsTests::test_angle_bracket_and_escaped_quote_links_are_checked`
- Independent review: qa-seat-BG1920 (qa) APPROVE (2026-12-12).
- Known issues:
  - unpriced (close gap): BG1920: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1920 --agent A`.
- Accountable: Darren Benson, who signed its report on 2026-12-13 over fingerprint ce862a46bcccb981.
- Report: RPT0058.

### BG1921: The lessons close tests over-claim: a tautological assertion, a changelog that overstates the nested-item fix, and a markdownlint test that ignores `MARKDOWNLINT_BIN`

- What changed: The lessons close tests over-claim: a tautological assertion, a changelog that overstates the nested-item fix, and a markdownlint test that ignores `MARKDOWNLINT_BIN` (1 point).
- Criteria passed:
  - AC1: The nested-item test asserts the bullet it produces, not a constant Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_lessons_close_ordered_item.py::NestedItemCloseTests::test_the_bullet_asserted_is_the_one_written`
  - AC2: The real-markdownlint test finds the linter through `MARKDOWNLINT_BIN` first, as the sibling tests do Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_lessons_close_ordered_item.py::RealMarkdownlintTests::test_the_linter_is_found_through_markdownlint_bin`
- Criteria not ticked: AC3.
- Independent review: qa-seat-BG1921 (qa) APPROVE (2026-12-12).
- Known issues:
  - unpriced (close gap): BG1921: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1921 --agent A`.
- Accountable: Darren Benson, who signed its report on 2026-12-13 over fingerprint ce862a46bcccb981.
- Report: RPT0058.

### BG1923: `evidence_pack._unreadable_place` has unpinned branches and a docstring that omits the forms it names

- What changed: `evidence_pack._unreadable_place` has unpinned branches and a docstring that omits the forms it names (1 point).
- Criteria passed:
  - AC1: Each branch of `_unreadable_place` (non-list rows, keyless mapping, keyless section with rows) has a test asserting the place returned Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_evidence_pack_build.py::UnreadablePlaceTests::test_each_branch_names_its_place`
- Criteria not ticked: AC2.
- Independent review: qa-seat-BG1923 (qa) APPROVE (2026-12-12).
- Known issues:
  - unpriced (close gap): BG1923: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1923 --agent A`.
- Accountable: Darren Benson, who signed its report on 2026-12-13 over fingerprint ce862a46bcccb981.
- Report: RPT0058.

### BG1924: `sprint_report.fingerprint` raises on a section whose `not_measured` is a string

- What changed: `sprint_report.fingerprint` raises on a section whose `not_measured` is a string (1 point).
- Criteria passed:
  - AC1: `fingerprint` over a report with a string `not_measured` returns a digest or refuses with a message naming the section, never an AttributeError Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_sprint_report.py::FingerprintShapeTests::test_a_string_not_measured_is_read_or_refused_by_name`
  - AC2: A report with a mapping `not_measured` fingerprints exactly as before Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_sprint_report.py::FingerprintShapeTests::test_a_mapping_not_measured_is_unchanged`
- Independent review: qa-seat-BG1924 (qa) APPROVE (2026-12-13).
- Known issues:
  - unpriced (close gap): BG1924: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1924 --agent A`.
- Accountable: Darren Benson, who signed its report on 2026-12-13 over fingerprint ce862a46bcccb981.
- Report: RPT0058.

### BG1925: The close's "no closing token reading" warning names the Claude transcript variable for every harness whose reading is None

- What changed: The close's "no closing token reading" warning names the Claude transcript variable for every harness whose reading is None (1 point).
- Criteria passed:
  - AC1: The unmeasured-close warning names `SDLC_STUDIO_TRANSCRIPTS` only for a harness that reads transcripts from a folder Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_run_state.py::UnmeasuredCloseWarningTests::test_the_variable_is_named_only_for_a_transcript_harness`
  - AC2: A transcript with no usage record is worded as such, not as a missing transcript Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_run_state.py::UnmeasuredCloseWarningTests::test_a_transcript_without_usage_is_worded_as_such`
- Independent review: qa-seat-BG1925 (qa) APPROVE (2026-12-12).
- Known issues:
  - unpriced (close gap): BG1925: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1925 --agent A`.
- Accountable: Darren Benson, who signed its report on 2026-12-13 over fingerprint ce862a46bcccb981.
- Report: RPT0058.

### BG1926: The handoff index carries a stale `Last Updated` stamp and `reconcile` does not judge it

- What changed: The handoff index carries a stale `Last Updated` stamp and `reconcile` does not judge it (1 point).
- Criteria passed:
  - AC1: `reconcile` reports a stale-index-stamp for the handoff index when its stamp is older than its newest row, and `apply` restamps it Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_reconcile.py::HandoffIndexStampTests::test_a_stale_handoff_stamp_is_drift_and_apply_restamps_it`
  - AC2: `sdlc-studio/handoffs/_index.md` carries the stamp its rows derive, and the `meta_index_drift` docstring names every index it judges Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_reconcile.py::HandoffIndexStampTests::test_the_committed_handoff_index_is_current`
- Independent review: qa-seat-BG1926 (qa) APPROVE (2026-12-12).
- Known issues:
  - unpriced (close gap): BG1926: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1926 --agent A`.
- Accountable: Darren Benson, who signed its report on 2026-12-13 over fingerprint ce862a46bcccb981.
- Report: RPT0058.

### BG1927: The close-owned carve-out in `gate.py` excuses a key line in a four-space indented code block and reads a triple-backtick inline span as a fence

- What changed: The close-owned carve-out in `gate.py` excuses a key line in a four-space indented code block and reads a triple-backtick inline span as a fence (2 points).
- Criteria passed:
  - AC1: A key line inside a four-space indented code block is not excused as close-owned Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_gate_close_owned_git_config.py::IndentedBlockTests::test_an_indented_code_block_key_is_not_close_owned`
  - AC2: A line opening with a triple-backtick inline span does not flip fence parity Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_gate_close_owned_git_config.py::FenceParityTests::test_an_inline_triple_backtick_span_is_not_a_fence`
- Criteria not ticked: AC3.
- Independent review: qa-seat-BG1927 (qa) APPROVE (2026-12-13); engineering-seat-BG1927-a7ba58273ab570ae6 (engineering) APPROVE (2026-12-13).
- Known issues:
  - BG1971 (Low): The carve-out's code reader still over-reads indented heading and break lines, its lazy-continuation guard is unpinned, and the BG1927 fragment over-claims - deferred, ruled by Claude (orchestrator).
- Accountable: Darren Benson, who signed its report on 2026-12-13 over fingerprint ce862a46bcccb981.
- Report: RPT0058.

### BG1929: The grep verb's documented flag contract is stale, a dash token after `-e` is read as a path, and dropping the break after `--` survives

- What changed: The grep verb's documented flag contract is stale, a dash token after `-e` is read as a path, and dropping the break after `--` survives (1 point).
- Criteria passed:
  - AC1: A dash token after `-e <pattern>` is refused or read as a flag by a stated rule Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_verify_ac_grep_flags.py::DashTokenTests::test_a_dash_token_after_e_is_not_a_path`
  - AC2: A known flag after `--` is taken as a path, pinned by a test that fails without the break Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_verify_ac_grep_flags.py::DashTokenTests::test_a_known_flag_after_double_dash_is_a_path`
- Criteria not ticked: AC3.
- Independent review: qa-seat-BG1929 (qa) APPROVE (2026-12-12).
- Known issues:
  - unpriced (close gap): BG1929: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1929 --agent A`.
- Accountable: Darren Benson, who signed its report on 2026-12-13 over fingerprint ce862a46bcccb981.
- Report: RPT0058.

### BG1930: No production caller passes `built_checklist=` to `build_report`, so every build and close pays a second live checklist pass

- What changed: No production caller passes `built_checklist=` to `build_report`, so every build and close pays a second live checklist pass (1 point).
- Criteria passed:
  - AC1: `cmd_build` and the close pass `built_checklist=` to `build_report`, so each makes one checklist pass Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_sprint_report.py::BuildCallersChecklistTests::test_cmd_build_makes_one_checklist_pass`
  - AC2: The BG1887 changelog fragment states what the callers now do Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_sprint_report.py::BuildCallersChecklistTests::test_the_bg1887_fragment_states_what_the_callers_do`
- Independent review: qa-seat-BG1930 (qa) APPROVE (2026-12-13).
- Known issues:
  - unpriced (close gap): BG1930: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1930 --agent A`.
  - BG1977 (Low): Paperwork left stale by the sweep: PRD annex row, EP0387 link title, BG0646 AC1 wording, BG1930 AC2 stamp, and two unpinned annex and changelog paths - deferred, ruled by Claude (orchestrator).
- Accountable: Darren Benson, who signed its report on 2026-12-13 over fingerprint ce862a46bcccb981.
- Report: RPT0058.

### BG1931: `_epic_cell_is_derivable` and `_spell_epic_deps` docstrings over-claim, and the lossy cases have no tests

- What changed: `_epic_cell_is_derivable` and `_spell_epic_deps` docstrings over-claim, and the lossy cases have no tests (1 point).
- Criteria passed:
  - AC1: Punctuation-only marks and duplicates in a Deps cell are either preserved or named as lost in the docstring, with a test for each Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_reconcile.py::EpicDepsCellTests::test_marks_and_duplicates_are_handled_as_documented`
- Criteria not ticked: AC2.
- Independent review: qa-seat-BG1931 (qa) APPROVE (2026-12-12).
- Known issues:
  - unpriced (close gap): BG1931: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1931 --agent A`.
- Accountable: Darren Benson, who signed its report on 2026-12-13 over fingerprint ce862a46bcccb981.
- Report: RPT0058.

### BG1932: `spend_corrections.record` rewrites the ledger without the allocation lock, and the ledger's edge cases are unpinned

- What changed: `spend_corrections.record` rewrites the ledger without the allocation lock, and the ledger's edge cases are unpinned (2 points).
- Criteria passed:
  - AC1: Two concurrent `record` calls both land their rows Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_spend_correction.py::LedgerConcurrencyTests::test_concurrent_records_both_land`
  - AC2: An open run is refused naming that it is open Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_spend_correction.py::LedgerRefusalTests::test_an_open_run_is_refused_as_open`
  - AC3: The damaged-ledger refusal, the default author, the trailing-newline repair and the superseded order each have a test Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_spend_correction.py::LedgerEdgeTests::test_damaged_ledger_default_author_newline_and_order_are_pinned`
- Independent review: qa-seat-BG1932 (qa) APPROVE (2026-12-12).
- Known issues:
  - unpriced (close gap): BG1932: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1932 --agent A`.
- Accountable: Darren Benson, who signed its report on 2026-12-13 over fingerprint ce862a46bcccb981.
- Report: RPT0058.

### BG1933: The stale-transcript time in `run_state.resolve_session` is pinned by no test, and `telemetry.py` re-declares the UTC stamp pattern

- What changed: The stale-transcript time in `run_state.resolve_session` is pinned by no test, and `telemetry.py` re-declares the UTC stamp pattern (1 point).
- Criteria passed:
  - AC1: The no-live-transcript reason's last-written time is asserted in a test against a frozen file Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_run_state.py::StaleTranscriptReasonTests::test_the_reason_names_the_last_written_time`
  - AC2: `telemetry.py` uses `sdlc_md._ISO_Z`, and the one-stamp check fails on a re-declared constant Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_telemetry.py::OneStampReaderTests::test_no_module_redeclares_the_stamp_constant`
- Independent review: qa-seat-BG1933 (qa) APPROVE (2026-12-12).
- Known issues:
  - unpriced (close gap): BG1933: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1933 --agent A`.
- Accountable: Darren Benson, who signed its report on 2026-12-13 over fingerprint ce862a46bcccb981.
- Report: RPT0058.

### BG1934: The `found is not None` guard in `_resolve_config_tokens` is unpinned, and `reference-config.md` never names `coverage.e2e` as a dotted key

- What changed: The `found is not None` guard in `_resolve_config_tokens` is unpinned, and `reference-config.md` never names `coverage.e2e` as a dotted key (1 point).
- Criteria passed:
  - AC1: A coverage figure set to null leaves its token unresolved, pinned by a test Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_init.py::ConfigTokenNullTests::test_a_null_figure_is_left_unfilled`
- Criteria not ticked: AC2.
- Independent review: qa-seat-BG1934 (qa) APPROVE (2026-12-12).
- Known issues:
  - unpriced (close gap): BG1934: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1934 --agent A`.
- Accountable: Darren Benson, who signed its report on 2026-12-13 over fingerprint ce862a46bcccb981.
- Report: RPT0058.

### BG1935: The TRD refresh test leaves the spend-corrections Writer cell unpinned and carries a 124-character docstring line

- What changed: The TRD refresh test leaves the spend-corrections Writer cell unpinned and carries a 124-character docstring line (1 point).
- Criteria passed:
  - AC1: The test asserts the spend-corrections row's Writer cell names `spend_corrections.py` Verify: `pytest tools/tests/test_lean_trd_refresh.py::CommittedRecordsTests::test_the_spend_corrections_writer_cell_is_pinned`
- Criteria not ticked: AC2.
- Independent review: qa-seat-BG1935 (qa) APPROVE (2026-12-12).
- Known issues:
  - unpriced (close gap): BG1935: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1935 --agent A`.
- Accountable: Darren Benson, who signed its report on 2026-12-13 over fingerprint ce862a46bcccb981.
- Report: RPT0058.

### BG1936: `reference-sprint.md` Dollar cost paragraph says a request-billed Copilot run drops the shared id's price, but a unit row follows its own harness

- What changed: `reference-sprint.md` Dollar cost paragraph says a request-billed Copilot run drops the shared id's price, but a unit row follows its own harness (1 point).
- Criteria passed: none ticked.
- Criteria not ticked: AC1.
- Independent review: qa-seat-BG1936 (qa) APPROVE (2026-12-12).
- Known issues:
  - unpriced (close gap): BG1936: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1936 --agent A`.
- Accountable: Darren Benson, who signed its report on 2026-12-13 over fingerprint ce862a46bcccb981.
- Report: RPT0058.

### BG1937: The close review anchor's "earliest of three stamps" is unpinned once a prose commit exists

- What changed: The close review anchor's "earliest of three stamps" is unpinned once a prose commit exists (1 point).
- Criteria passed:
  - AC1: A test where the working-tree mtime is the earliest stamp and one where the last commit is the earliest each fail under a prose-only dating mutant Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_sprint.py::CloseReviewAnchorDatingTests::test_each_of_the_three_stamps_can_be_the_earliest`
- Independent review: qa-seat-BG1937 (qa) APPROVE (2026-12-13).
- Known issues:
  - unpriced (close gap): BG1937: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1937 --agent A`.
- Accountable: Darren Benson, who signed its report on 2026-12-13 over fingerprint ce862a46bcccb981.
- Report: RPT0058.

### BG1938: `test_repo_hygiene` `ProbeIsolationTests` snapshots `tests/` including `__pycache__`, so a concurrent pytest run fails it

- What changed: `test_repo_hygiene` `ProbeIsolationTests` snapshots `tests/` including `__pycache__`, so a concurrent pytest run fails it (1 point).
- Criteria passed:
  - AC1: The snapshot ignores `__pycache__` and compiled files, so a concurrent compile does not fail the test, while a real fixture written under tests/ still does Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_repo_hygiene.py::ProbeIsolationTests::test_a_concurrent_pyc_does_not_fail_the_snapshot`
- Independent review: qa-seat-BG1938 (qa) APPROVE (2026-12-12).
- Known issues:
  - unpriced (close gap): BG1938: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1938 --agent A`.
- Accountable: Darren Benson, who signed its report on 2026-12-13 over fingerprint ce862a46bcccb981.
- Report: RPT0058.

### BG1939: A reopened status carries a note holding a release tag beside other words or a date

- What changed: A reopened status carries a note holding a release tag beside other words or a date (1 point).
- Criteria passed:
  - AC1: A note containing a release tag or a date anywhere is not carried onto a reopened status Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_transition.py::CarriedDecorationTests::test_a_note_with_a_tag_or_date_inside_is_dropped`
  - AC2: The release-tag pattern and the parenthesis guard each have a test that fails when changed Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_transition.py::CarriedDecorationTests::test_the_tag_pattern_and_parenthesis_guard_are_pinned`
- Independent review: qa-seat-BG1939 (qa) APPROVE (2026-12-12).
- Known issues:
  - unpriced (close gap): BG1939: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1939 --agent A`.
- Accountable: Darren Benson, who signed its report on 2026-12-13 over fingerprint ce862a46bcccb981.
- Report: RPT0058.

### BG1940: The single-harness rule in `_stamp_harness` is pinned for one order only and the zero-token count is unpinned

- What changed: The single-harness rule in `_stamp_harness` is pinned for one order only and the zero-token count is unpinned (1 point).
- Criteria passed:
  - AC1: A run with Claude and a non-Claude stamp in either order names no harness Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_stamp_harness_branches.py::StampHarnessOrderTests::test_two_harnesses_name_none_in_either_order`
  - AC2: A stamp with zero tokens counts as a reading Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_stamp_harness_branches.py::StampHarnessOrderTests::test_a_zero_token_stamp_is_a_reading`
- Independent review: qa-seat-BG1940 (qa) APPROVE (2026-12-13).
- Known issues:
  - unpriced (close gap): BG1940: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1940 --agent A`.
- Accountable: Darren Benson, who signed its report on 2026-12-13 over fingerprint ce862a46bcccb981.
- Report: RPT0058.

### BG1941: The report's run Dollar cost prices a mixed-harness run by one harness's price block, and the BG1888 changelog over-claims

- What changed: The report's run Dollar cost prices a mixed-harness run by one harness's price block, and the BG1888 changelog over-claims (2 points).
- Criteria passed:
  - AC1: The Dollar cost row of a run two harnesses read prices each harness's tokens at its own prices Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_sprint_report.py::MixedHarnessDollarTests::test_each_harness_is_priced_at_its_own_rates`
  - AC2: The `by_harness` lower-bound path has a test that fails when a model missing from the split is dropped Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_sprint_report.py::MixedHarnessDollarTests::test_the_lower_bound_names_a_model_not_in_the_split`
- Criteria not ticked: AC3.
- Independent review: qa-seat-BG1941 (qa) APPROVE (2026-12-13).
- Known issues:
  - unpriced (close gap): BG1941: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1941 --agent A`.
- Accountable: Darren Benson, who signed its report on 2026-12-13 over fingerprint ce862a46bcccb981.
- Report: RPT0058.

### BG1942: The owes, abandoned and unreached print sites in `_seal_units` are unpinned and the BG1852 fragment names only three lines

- What changed: The owes, abandoned and unreached print sites in `_seal_units` are unpinned and the BG1852 fragment names only three lines (1 point).
- Criteria passed:
  - AC1: The owes, ruled-out and unreached lines of the seal print a v3 unit by its file id, each with a test Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_sprint.py::SealUnitsV3SpellingTests::test_every_seal_line_names_the_file_id`
- Criteria not ticked: AC2.
- Independent review: qa-seat-BG1942 (qa) APPROVE (2026-12-13).
- Known issues:
  - unpriced (close gap): BG1942: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1942 --agent A`.
- Accountable: Darren Benson, who signed its report on 2026-12-13 over fingerprint ce862a46bcccb981.
- Report: RPT0058.

### BG1944: The close dry-run's validate detail says "outside the diff and the scope" on a clean tree

- What changed: The close dry-run's validate detail says "outside the diff and the scope" on a clean tree (1 point).
- Criteria passed:
  - AC1: On a clean tree the validate detail names the caller's scope without mentioning a diff Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_gate.py::ValidateScopeLabelTests::test_a_clean_tree_names_only_the_callers_scope`
- Independent review: qa-seat-BG1944 (qa) APPROVE (2026-12-13); engineering-seat-BG1944-af55d5e98cce11577 (engineering) APPROVE (2026-12-13).
- Known issues: none recorded.
- Accountable: Darren Benson, who signed its report on 2026-12-13 over fingerprint ce862a46bcccb981.
- Report: RPT0058.

### BG1946: `verify_ac` restamp tests leave the holder-count comparison, the Affects bracket guard and an expression swap unpinned

- What changed: `verify_ac` restamp tests leave the holder-count comparison, the Affects bracket guard and an expression swap unpinned (1 point).
- Criteria passed: none ticked.
- Criteria not ticked: AC1, AC2.
- Independent review: qa-seat-BG1946 (qa) APPROVE (2026-12-13).
- Known issues:
  - unpriced (close gap): BG1946: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1946 --agent A`.
- Accountable: Darren Benson, who signed its report on 2026-12-13 over fingerprint ce862a46bcccb981.
- Report: RPT0058.

### BG1952: `_twin_edits` raises AttributeError on a bare-string `not_measured` marker

- What changed: `_twin_edits` raises AttributeError on a bare-string `not_measured` marker (1 point).
- Criteria passed:
  - AC1: A stored report whose `not_measured` marker is a bare string is read without raising. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_sprint_report.py::TwinEditsBareMarkerTests::test_a_bare_string_not_measured_marker_does_not_raise`
- Independent review: qa-seat-BG1952 (qa) APPROVE (2026-12-14).
- Known issues:
  - BG1952 (Medium): `_twin_edits` raises AttributeError on a bare-string `not_measured` marker - deferred, ruled by Claude (orchestrator).
  - unpriced (close gap): BG1952: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1952 --agent A`.
- Accountable: Darren Benson, who signed its report on 2026-12-14 over fingerprint 54215323b59218e7.
- Report: RPT0059.

### BG1954: artifact.py new leaves {{steps}} and {{fix}} placeholders in a bug body when they are omitted

- What changed: artifact.py new leaves {{steps}} and {{fix}} placeholders in a bug body when they are omitted (1 point).
- Criteria passed:
  - AC1: artifact.py new --type bug without steps or fix is refused, naming both fields, and writes nothing. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_artifact.py::BugOmittedStepsFixTests::test_new_bug_without_steps_or_fix_is_refused`
  - AC2: The same omission is refused on --dry-run. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_artifact.py::BugOmittedStepsFixTests::test_dry_run_refuses_the_same_omission`
- Independent review: qa-seat-BG1954 (qa) APPROVE (2026-12-14).
- Known issues:
  - BG1954 (Medium): artifact.py new leaves {{steps}} and {{fix}} placeholders in a bug body when they are omitted - deferred, ruled by Claude (orchestrator).
  - unpriced (close gap): BG1954: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1954 --agent A`.
- Accountable: Darren Benson, who signed its report on 2026-12-14 over fingerprint 54215323b59218e7.
- Report: RPT0059.

### BG1955: Lane land suite selection missed `test_close_cost_regression.py` and `test_lean_no_depth_gate.py` for a transition.py change

- What changed: Lane land suite selection missed `test_close_cost_regression.py` and `test_lean_no_depth_gate.py` for a transition.py change (3 points).
- Criteria passed:
  - AC1: A transition.py change selects `test_close_cost_regression.py`. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_gate_selection_reaches_loaders.py::TransitionSelectionTests::test_transition_change_selects_close_cost_regression`
  - AC2: A transition.py change selects `test_lean_no_depth_gate.py`. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_gate_selection_reaches_loaders.py::TransitionSelectionTests::test_transition_change_selects_lean_no_depth_gate`
- Independent review: qa-seat-BG1955 (qa) APPROVE (2026-12-14); engineering-seat-BG1955-agent-bg1955-eng (engineering) APPROVE (2026-12-14).
- Known issues:
  - BG1955 (Medium): Lane land suite selection missed `test_close_cost_regression.py` and `test_lean_no_depth_gate.py` for a transition.py change - deferred, ruled by Claude (orchestrator).
  - unpriced (close gap): BG1955: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1955 --agent A`.
- Accountable: Darren Benson, who signed its report on 2026-12-14 over fingerprint 54215323b59218e7.
- Report: RPT0059.

### BG1956: transition.py lets an ungated Ready entry reach Done without Affects or Points, and accepts Done to Ready unasked

- What changed: transition.py lets an ungated Ready entry reach Done without Affects or Points, and accepts Done to Ready unasked (2 points).
- Criteria passed:
  - AC1: A story that entered Ready ungated is refused at Done while it lacks Affects or Points; a story that met the Definition of Ready at Ready is not asked again at Done (BG1912, D0718). Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_transition.py::UngatedReadyTests::test_ungated_ready_entry_needs_affects_and_points_for_done`
  - AC2: Done to Ready is refused without `--force`, and `--force` reopens it (D0718). Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_transition.py::UngatedReadyTests::test_done_to_ready_needs_an_explicit_ask`
- Independent review: qa-seat-BG1956 (qa) APPROVE (2026-12-14); engineering-seat-BG1956-agent-bg1956-eng (engineering) APPROVE (2026-12-14).
- Known issues:
  - BG1956 (Medium): transition.py lets an ungated Ready entry reach Done without Affects or Points, and accepts Done to Ready unasked - deferred, ruled by Claude (orchestrator).
  - unpriced (close gap): BG1956: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1956 --agent A`.
- Accountable: Darren Benson, who signed its report on 2026-12-14 over fingerprint 54215323b59218e7.
- Report: RPT0059.

### BG1960: lessons: add --global refusal names no placeholder, fence info string is exempt, unclosed-fence scan is quadratic

- What changed: lessons: add --global refusal names no placeholder, fence info string is exempt, unclosed-fence scan is quadratic (2 points).
- Criteria passed:
  - AC1: The add --global refusal names each unfilled placeholder in its message. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_lessons_placeholders.py::RefusalNamesPlaceholderTests::test_refusal_message_names_the_placeholder`
  - AC2: A placeholder in a fence info string is refused. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_lessons_placeholders.py::RefusalNamesPlaceholderTests::test_placeholder_in_fence_info_string_is_refused`
  - AC3: Three thousand unclosed fence openers scan in linear time. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_lessons_placeholders.py::RefusalNamesPlaceholderTests::test_unclosed_fence_scan_is_linear`
- Independent review: qa-seat-BG1960 (qa) APPROVE (2026-12-14); engineering-seat-BG1960-agent-bg1960-eng (engineering) APPROVE (2026-12-14).
- Known issues:
  - BG1960 (Low): lessons: add --global refusal names no placeholder, fence info string is exempt, unclosed-fence scan is quadratic - deferred, ruled by Claude (orchestrator).
  - unpriced (close gap): BG1960: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1960 --agent A`.
- Accountable: Darren Benson, who signed its report on 2026-12-14 over fingerprint 54215323b59218e7.
- Report: RPT0059.

### BG1964: A review round allowed past the cap is counted as round one of a new delivery, so the carry at the cap never fires

- What changed: A review round allowed past the cap is counted as round one of a new delivery, so the carry at the cap never fires (2 points).
- Criteria passed:
  - AC1: A REJECT recorded in a round a ruling allowed past the cap stands at the cap, so the unit can be carried naming the bug that holds its findings, and the close counts it answered Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_critic_carry.py::RulingRoundCarryTests::test_a_ruled_round_reject_can_be_carried`
- Independent review: qa-seat-BG1964 (qa) APPROVE (2026-12-14).
- Known issues:
  - BG1964 (Medium): A review round allowed past the cap is counted as round one of a new delivery, so the carry at the cap never fires - deferred, ruled by Claude (orchestrator).
  - unpriced (close gap): BG1964: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1964 --agent A`.
- Accountable: Darren Benson, who signed its report on 2026-12-14 over fingerprint 54215323b59218e7.
- Report: RPT0059.

### BG1953: Mixed-harness pricing misprices a delegated lane under `copilot_billing`: requests

- What changed: Mixed-harness pricing misprices a delegated lane under `copilot_billing`: requests (3 points).
- Criteria passed:
  - AC1: A Copilot session plus a Codex lane under `copilot_billing`: requests prices the Copilot requests per request, not per token. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_report_pricing_snapshot.py::MixedHarnessDelegatedTests::test_copilot_session_with_codex_lane_prices_requests`
  - AC2: A delegated Copilot lane in a two-harness run is priced on the request basis, not by the raw table. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_lane_priced.py::MixedHarnessDelegatedTests::test_delegated_copilot_lane_uses_request_basis`
- Independent review: qa-seat-BG1953 (qa) APPROVE (2026-12-14).
- Known issues:
  - BG1953 (Medium): Mixed-harness pricing misprices a delegated lane under `copilot_billing`: requests - deferred, ruled by Claude (orchestrator).
  - unpriced (close gap): BG1953: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1953 --agent A`.
- Accountable: Darren Benson, who signed its report on 2026-12-14 over fingerprint 54215323b59218e7.
- Report: RPT0059.

### BG1957: Status aliases are not applied by `reconcile.find_data_header` or by `row_from_header` callers

- What changed: Status aliases are not applied by `reconcile.find_data_header` or by `row_from_header` callers (2 points).
- Criteria passed:
  - AC1: reconcile adds a missing row with the aliased status column filled. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_reconcile.py::StatusAliasRowTests::test_reconcile_fills_an_aliased_status_column`
  - AC2: artifact.py, `file_finding.py` and `triage_noise.py` fill an aliased status column. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_sdlc_md.py::StatusAliasRowTests::test_every_row_from_header_caller_passes_aliases`
- Independent review: qa-seat-BG1957 (qa) APPROVE (2026-12-14).
- Known issues:
  - BG1957 (Medium): Status aliases are not applied by `reconcile.find_data_header` or by `row_from_header` callers - deferred, ruled by Claude (orchestrator).
  - unpriced (close gap): BG1957: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1957 --agent A`.
- Accountable: Darren Benson, who signed its report on 2026-12-14 over fingerprint 54215323b59218e7.
- Report: RPT0059.

### BG1959: Markdown writers: star-log Status bullet after a paragraph or thematic break, and fence reader ignores container boundaries

- What changed: Markdown writers: star-log Status bullet after a paragraph or thematic break, and fence reader ignores container boundaries (2 points).
- Criteria passed:
  - AC1: A star log ending in a paragraph or thematic break gets a star Status bullet. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_lessons_close_ordered_item.py::StarLogMarkerTests::test_star_log_after_paragraph_or_break_gets_a_star_bullet`
  - AC2: The fence reader and the BG1927 fragment agree on container boundaries. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_gate.py::FenceContainerBoundaryTests::test_list_then_bare_quote_line_then_indented_key_is_not_excused`
- Independent review: qa-seat-BG1959 (qa) APPROVE (2026-12-14); engineering-seat-BG1959-agent-bg1959-eng (engineering) APPROVE (2026-12-14).
- Known issues:
  - BG1959 (Low): Markdown writers: star-log Status bullet after a paragraph or thematic break, and fence reader ignores container boundaries - deferred, ruled by Claude (orchestrator).
  - unpriced (close gap): BG1959: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1959 --agent A`.
- Accountable: Darren Benson, who signed its report on 2026-12-14 over fingerprint 54215323b59218e7.
- Report: RPT0059.

### BG1961: Small wording and paperwork defects from the sweep

- What changed: Small wording and paperwork defects from the sweep (2 points).
- Criteria passed:
  - AC1: Validate over a named scope on a clean tree does not claim changed artefacts. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_gate.py::ValidateScopeLabelTests::test_named_scope_on_a_clean_tree_does_not_say_changed`
  - AC3: The evidence annex version is 1.5 for the `mixed_harness_dollars` mark (D0721). Verify: `grep -q 'Annex version 1.5.' .claude/skills/sdlc-studio/reference-evidence-schema.md`
  - AC4: BG1930 AC2's Verify runs a test that reads the BG1887 changelog fragment (D0719). Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_sprint_report.py::BuildCallersChecklistTests::test_the_bg1887_fragment_states_what_the_callers_do`
- Criteria not ticked: AC2, AC5, AC6.
- Independent review: qa-seat-BG1961 (qa) APPROVE (2026-12-14); engineering-seat-BG1961-agent-bg1961-eng (engineering) APPROVE (2026-12-14).
- Known issues:
  - BG1961 (Low): Small wording and paperwork defects from the sweep - deferred, ruled by Claude (orchestrator).
  - unpriced (close gap): BG1961: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1961 --agent A`.
- Accountable: Darren Benson, who signed its report on 2026-12-14 over fingerprint 54215323b59218e7.
- Report: RPT0059.

### BG1963: Order-, cwd- and timing-dependent tests fail in batch, under load or outside the repo root

- What changed: Order-, cwd- and timing-dependent tests fail in batch, under load or outside the repo root (3 points).
- Criteria passed:
  - AC1: The SprintSurfaceTests appetite test passes in a batch run. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_help_structure.py::SprintSurfaceTests::test_appetite_and_rolling_sections_name_every_recorded_field_and_flag`
- Criteria not ticked: AC2, AC3, AC4.
- Independent review: qa-seat-BG1963 (qa) APPROVE (2026-12-14).
- Known issues:
  - BG1963 (Medium): Order-, cwd- and timing-dependent tests fail in batch, under load or outside the repo root - deferred, ruled by Claude (orchestrator).
  - unpriced (close gap): BG1963: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1963 --agent A`.
- Accountable: Darren Benson, who signed its report on 2026-12-14 over fingerprint 54215323b59218e7.
- Report: RPT0059.

### BG1958: Money reporting: `delegated_split` docstring is untrue and reach is hidden when the whole Dollar row is NOT MEASURED

- What changed: Money reporting: `delegated_split` docstring is untrue and reach is hidden when the whole Dollar row is NOT MEASURED (2 points).
- Criteria passed:
  - AC2: A request-billed Copilot lane run names its reach when the whole Dollar row is NOT MEASURED. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_sprint_report.py::ReachWhenDollarNotMeasuredTests::test_request_billed_copilot_lane_run_names_its_reach`
- Criteria not ticked: AC1.
- Independent review: qa-seat-BG1958 (qa) APPROVE (2026-12-14).
- Known issues:
  - BG1958 (Medium): Money reporting: `delegated_split` docstring is untrue and reach is hidden when the whole Dollar row is NOT MEASURED - deferred, ruled by Claude (orchestrator).
  - unpriced (close gap): BG1958: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1958 --agent A`.
- Accountable: Darren Benson, who signed its report on 2026-12-14 over fingerprint 54215323b59218e7.
- Report: RPT0059.

### BG1962: Unpinned mutants found by the sweep's reviews

- What changed: Unpinned mutants found by the sweep's reviews (3 points).
- Criteria passed:
  - AC18: BG1884 round four: the greedy fence-body mutant (`(?:.*\n)??` for `(?:.*?\n)??` in `_CODE_SPAN_RE`, lessons.py ~254) is killed: a body with a bare placeholder between two closed fences is pinned as refused. Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_lessons_placeholders.py::EmptyFenceTests::test_a_placeholder_between_two_closed_fences_is_refused`
- Criteria not ticked: AC1, AC2, AC3, AC4, AC5, AC6, AC7, AC8, AC9, AC10, AC11, AC12, AC13, AC14, AC15, AC16, AC17.
- Independent review: qa-seat-BG1962 (qa) APPROVE (2026-12-14).
- Known issues:
  - BG1962 (Low): Unpinned mutants found by the sweep's reviews - deferred, ruled by Claude (orchestrator).
  - BG1968 (Low): BG1962 follow-ups: a `round_refusal` mutant survives, seven triple blank lines were added, and AC18 and Affects name the wrong places - deferred, ruled by Claude (orchestrator).
  - unpriced (close gap): BG1962: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1962 --agent A`.
- Accountable: Darren Benson, who signed its report on 2026-12-14 over fingerprint 54215323b59218e7.
- Report: RPT0059.

### BG1966: BG1956's comments, docstrings and changelog claim a gated/ungated Ready distinction the code cannot draw

- What changed: BG1956's comments, docstrings and changelog claim a gated/ungated Ready distinction the code cannot draw (1 point).
- Criteria passed:
  - AC1: Ready to Done under sprint.breakdown judgement warns and proceeds Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_transition.py::UngatedReadyTests::test_judgement_mode_warns_on_ready_to_done`
- Criteria not ticked: AC2.
- Independent review: qa-seat-BG1966 (qa) APPROVE (2026-12-14).
- Known issues:
  - unpriced (close gap): BG1966: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1966 --agent A`.
- Accountable: Darren Benson, who signed its report on 2026-12-14 over fingerprint 54215323b59218e7.
- Report: RPT0059.

### BG1967: transition.py reopens a Done story through Draft, Planned, In Progress or Review without --force

- What changed: transition.py reopens a Done story through Draft, Planned, In Progress or Review without --force (2 points).
- Criteria passed:
  - AC1: Every move from Done to a non-terminal status is refused without --force, and --force reopens it Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_transition_reopen.py::ReopenFromDoneTests::test_every_move_out_of_done_needs_force`
- Independent review: qa-seat-BG1967 (qa) APPROVE (2026-12-14).
- Known issues:
  - unpriced (close gap): BG1967: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1967 --agent A`.
- Accountable: Darren Benson, who signed its report on 2026-12-14 over fingerprint 54215323b59218e7.
- Report: RPT0059.

### BG1973: The Ctrl-C lane-land test's timer can SIGINT the test process up to 30 seconds later, failing whatever test runs next

- What changed: The Ctrl-C lane-land test's timer can SIGINT the test process up to 30 seconds later, failing whatever test runs next (1 point).
- Criteria passed:
  - AC1: Given the Ctrl-C test's timer, driven deterministically (an injected short deadline or a child that never starts, no real 30 second wait), when the test ends, then the timer thread has stopped without sending SIGINT, and the existing Ctrl-C test joins its timer for no less than the timer's own deadline, so no later test in the process receives one Verify: `pytest .claude/skills/sdlc-studio/scripts/tests/test_lane_land_commit_timeout_group.py::LandCommitTimeoutKillsHooksTests::test_the_ctrl_c_timer_never_fires_after_its_test_ends`
- Independent review: qa-seat-BG1973 (qa) APPROVE (2026-12-14).
- Known issues:
  - BG1973 (Medium): The Ctrl-C lane-land test's timer can SIGINT the test process up to 30 seconds later, failing whatever test runs next - deferred, ruled by Claude (orchestrator).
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
  - BG1969 (Medium): Bugs minted by artifact.py batch and by triage still carry the {{steps}} and {{fix}} placeholders, and the shipped agent template teaches the refused form - deferred, ruled by Claude (orchestrator).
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
  - BG1970 (Medium): The review-currency carve-out excuses a close-owned key that CommonMark reads as code after a list item's heading line or after a fence opened in another container - deferred, ruled by Claude (orchestrator).
  - cost (close gap): RETRO0174: 2,619,737 priced input-equivalent tokens per gate-cleared point (20,957,899 over 8 point(s)) is 2.14 x the baseline 1,226,056 per point, the median of the 5 most recent priced runs (RETRO0162, RETRO0165, RETRO0166, RETRO0172, RETRO0173), over 1.5 x. Per unit (priced span): BG1973 3,017,854; BG1970 13,259,050; US1439 9,102,295; BG1969 14,000,603; unattributed remainder 0, clamped from -18,421,903: the unit spans overlap, so their costs sum past the run's total. The retro names the cause under `## Cost`.
  - unpriced (close gap): BG1970: its cost is NOT MEASURED - no agent returned for it was priced from its own transcript; price one with `sprint.py lane return --units BG1970 --agent A`.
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
- Accountable: Darren Benson, who signed its report on 2026-12-14 over fingerprint 096db57b2e68d50d.
- Report: RPT0060.

## Known issues not tied to one change

The reports' known issues whose id and detail name none of the changes above.

- CR0784 (Medium): Prevent or retire lesson LC-051 (a spec claim pins its own row) - not-stop-ship, ruled by orchestrator.
- BG1972 (Low): The test-selection head's 40-line boundary is unpinned and three test-selection comments overstate or run long - deferred, ruled by Claude (orchestrator).
- BG1974 (Low): lessons close takes its Status marker from a line inside a raw HTML block, and skips a four-space-indented <!-- as a comment - deferred, ruled by Claude (orchestrator).
- BG1975 (Low): The lessons fence opener's no-backtick info string is unpinned, so widening it to any text survives - deferred, ruled by Claude (orchestrator).
- BG1976 (Low): A status alias that matches another recognised column name fills that column with the wrong value and drops the status - deferred, ruled by Claude (orchestrator).
- BG1978 (Low): Two transition tests are looser than the behaviour they guard: the sealed-run reopen check and the Ready-to-Done downgraded-miss claim - deferred, ruled by Claude (orchestrator).
- CR0788 (Medium): Prevent or retire lesson LC-061 (a reviewer's in-scope pre-existing shape becomes a bug at once) - deferred, ruled by Claude (orchestrator).

## Accountability

Each change names the principal recorded on its report's signature, with the signing date and the fingerprint signed. The signature is the one the run's committed record holds, and the report's figures re-derive that fingerprint; a report they no longer re-derive, or whose own signature the run record does not hold, refuses the pack. A signature entered under delegation says so and names the decision that authorised it. No record names an accountable person per unit, so every change of a report names that report's signer; a blank principal, one that reads as an agent or one the review ledgers record as an author of that report's own units refuses the pack.
