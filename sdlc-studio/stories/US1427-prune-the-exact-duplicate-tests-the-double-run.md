# US1427: Prune the exact duplicate tests, the double run by import, the deleted-module guards and a stale assertion, each mutation-checked

> **Status:** Done
> **Risk-class:** elevated
> **Delivers:** CR0773
> **Created:** 2026-12-06
> **Created-by:** sdlc-studio new
> **Raised-by:** sdlc-studio; agent; v1
> **Affects:** .claude/skills/sdlc-studio/scripts/tests/test_lean_goal_note_ratio_spelling.py, .claude/skills/sdlc-studio/scripts/tests/test_test_hygiene.py, .claude/skills/sdlc-studio/scripts/tests/test_sdlc_md.py, .claude/skills/sdlc-studio/scripts/tests/test_table_parsers.py, .claude/skills/sdlc-studio/scripts/tests/test_validate.py, .claude/skills/sdlc-studio/scripts/tests/test_readiness.py, .claude/skills/sdlc-studio/scripts/tests/test_second_seat.py, .claude/skills/sdlc-studio/reference-sprint.md, sdlc-studio/stories/US0345-rename-audit-py-and-audit-check-py-update.md, sdlc-studio/stories/US0346-update-tests-reference-scripts-md-and-changelog.md, sdlc-studio/bugs/BG1278-bg1274-s-parity-test-fixture-names-the-retired.md, changelog.d/US1427.md
> **Epic:** EP0403
> **Points:** 3
> **Persona:** Abena Osei

## User Story

**As a** Abena Osei
**I want** Prune the exact duplicate tests, the double run by import, the deleted-module guards and a stale assertion, each mutation-checked
**So that** CR0773 is delivered by work that can be planned and checked

### Targets (found by the design pass, 2026-12-06)

The QA audit's notes were not saved, so these were re-found by an AST body hash over every
`tests/test_*.py`, a sweep for test classes bound by `from test_x import`, and a read of each
candidate. Times were measured on this machine at a load average of about 20 on 8 cores, so read
them as relative.

1. **Double run by import (1 test, 9.35 s).** `test_lean_goal_note_ratio_spelling.py:24` binds
   `GoalNoteRatioNumericTests` at module level, so both runners collect
   `test_lean_goal_note_ratio_spelling.py::GoalNoteRatioNumericTests::test_equal_ratios_written_differently_agree`
   a second time: two more stubbed closes. It is the only such binding in the skill's tests
   (`_LaneFixture` and `_Fixture` are also bound by import, but carry no test method and are not
   collected).
2. **Exact duplicates (10 tests, milliseconds each).** Each repeats a test of the same function
   on the same input class, and the keeper is a superset:
   - `test_sdlc_md.py::TableCellsTests::test_escaped_pipe_does_not_shift_columns`,
     `::test_plain_row`, `::test_separator_and_non_table_are_none`, kept by
     `test_table_parsers.py::TableCellsTests`;
   - `test_sdlc_md.py::CanonicalStatusTests::test_strips_decoration`,
     `::test_multiword_wins_over_prefix`, `::test_exact_and_bold`, `::test_unrecognised_returns_none`,
     `::test_no_partial_word_match`, kept by `test_table_parsers.py::CanonicalStatusTests`;
   - `test_sdlc_md.py::RowAndHeaderTests::test_join_row_round_trips_pipe`, kept by
     `test_table_parsers.py::JoinRoundTripTests::test_round_trip_preserves_cells`;
   - `test_validate.py::LegacyPersonasMdTests::test_no_personas_anywhere_no_findings`, a
     byte-identical body of `test_validate.py::PersonaWellFormedTests::test_no_personas_dir_is_noop`.
3. **Deleted-module guards (2 tests, 6.85 s).** `test_readiness.py::RenameTests::test_no_shipped_file_references_the_old_module_names`
   (4.20 s) and `test_readiness.py::RenameDocsTests::test_the_suites_are_renamed_and_green`
   (2.65 s) re-read every shipped script and every test module to prove `audit.py` and
   `audit_check.py` stay gone after the US0345 rename. The one thing the guard ever caught was a
   test fixture naming `audit.py` (BG1278), not a defect a user could meet. Their stamps:
   US0345 AC1, US0346 AC1 and BG1278 AC1. The catalogue half of US0346 stays checked by its AC2.
4. **Stale assertion (1 assertion).** `test_second_seat.py::SecondSeatLedgerLimitTests::test_the_reference_states_the_single_sequence_limit`
   pins "until per-seat rounds (US1032, US1033) land" in `reference-sprint.md:119`, but D0693
   closed US1032 and US1033 Won't Implement, so the page promises work that will not come.

**Judged not safe to delete** (kept, with the reason): the per-entry-point discovery tests that
share names across `test_lessons.py`, `test_loop_guard.py`, `test_repo_map.py` and
`test_verify_ac.py` (each pins one entry point's use of `sdlc_md.discover_root`; deletion rule 2);
`SeverityVocabularyTests` in `test_artifact.py` and `test_file_finding.py` (same body, two
different writers); the `_Clock` busy-wait test in `test_kill_grace_interrupt.py` and
`test_lane_land_commit_timeout_group.py` (each pins its own module's copy of `_Clock`); and the
look-alike bodies inside `test_verify_ac.py` that differ only by input (subTest candidates, not
duplicates).

Test counts in the touched modules at HEAD (collected): 476 (spelling 5, readiness 71, sdlc_md
144, second_seat 11, table_parsers 20, test_hygiene 6, validate 219).

## Acceptance Criteria

### AC1: No test module binds another module's test class, so nothing runs twice

- **Given** the skill's test directory, where `test_lean_goal_note_ratio_spelling.py` binds `GoalNoteRatioNumericTests` by `from test_lean_goal_note_ratio_numeric import`, and a fixture directory holding one module that binds a sibling's TestCase class with a `test_` method and one that imports only the sibling module or a fixture class with no test method
- **When** a new sweep in `test_test_hygiene.py` reads each module's top-level `from test_* import` names against the classes that module defines with a `test` method
- **Then** the fixture's binding module is reported by file and name and the other is not (the positive and negative control), and the skill's tests report nothing: the spelling module reaches the numeric fixture through the module (`import test_lean_goal_note_ratio_numeric as numeric`), and `GoalNoteRatioNumericTests::test_equal_ratios_written_differently_agree` is collected once, from its own module. Fails on: a test class collected and run in a second module by import, at HEAD the spelling module
- **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_test_hygiene.py::DoubleRunByImportTests
- **Verified:** yes (2026-12-08)

### AC2: The ten exact duplicates are gone and their keepers still kill what they killed

- **Given** the ten duplicates listed under Targets item 2 and their keepers in `test_table_parsers.py` and `test_validate.py`
- **When** each duplicate is deleted, after the mutant its assertion pins is applied with `mutation.py run --edits` and is killed by the keeper (deletion rule 1), and any input a duplicate covers that no keeper row covers (for example `In Progress` followed by an em-dash note, or the `All\|Crew` cell) is moved into the keeper as a subTest row rather than dropped (rule 3)
- **Then** none of the ten node ids is collected, the keepers pass, each mutant's verdict is recorded in the hand-in's mutants file with the keeper as its test, and no keeper loses a kill it had. Fails on: a duplicate still run, or a deletion that leaves a mutant of `table_cells`, `canonical_status`, `join_row` or `check_personas` alive
- **Verify:** shell out=$(python3 -m pytest --collect-only -q -p no:cacheprovider .claude/skills/sdlc-studio/scripts/tests/test_sdlc_md.py .claude/skills/sdlc-studio/scripts/tests/test_validate.py) && ! printf '%s\n' "$out" | grep -qE 'test_sdlc_md\.py::(TableCellsTests|CanonicalStatusTests)::|::test_join_row_round_trips_pipe|::test_no_personas_anywhere_no_findings' && python3 -m pytest -q -p no:cacheprovider .claude/skills/sdlc-studio/scripts/tests/test_table_parsers.py .claude/skills/sdlc-studio/scripts/tests/test_validate.py::PersonaWellFormedTests::test_no_personas_dir_is_noop
- **Verified:** yes (2026-12-08)

### AC3: The rename guards go, and the criteria they verified are retired in the D0259 pattern

- **Given** `RenameTests::test_no_shipped_file_references_the_old_module_names` and `RenameDocsTests::test_the_suites_are_renamed_and_green` in `test_readiness.py`, and the three stamped criteria that name them (US0345 AC1, US0346 AC1, BG1278 AC1)
- **When** both tests are deleted, with any helper only they use (`_OLD_MODULE_PATTERNS`, `_DETECTOR`, `_shipped_py_files` if nothing else reads it), and the three criteria are rewritten in the same commit to `- **Verify:** manual - retired by US1427: <why>` with a `manual (<date>) - retired, superseded by US1427` Verified line
- **Then** neither test is defined, the rest of `RenameTests` (the call-site and public-command tests) still passes, no stamped selector names a deleted node, and no shipped behaviour loses a test: the user-facing `audit` command is still pinned by `RenameTests::test_the_public_audit_command_is_unchanged`. Fails on: a whole-tree scan kept for a module deleted months ago, or a deletion that strands a stamp
- **Verify:** shell ! grep -qE 'def test_(no_shipped_file_references_the_old_module_names|the_suites_are_renamed_and_green)\(' .claude/skills/sdlc-studio/scripts/tests/test_readiness.py && grep -q 'retired by US1427' sdlc-studio/stories/US0345-rename-audit-py-and-audit-check-py-update.md && grep -q 'retired by US1427' sdlc-studio/stories/US0346-update-tests-reference-scripts-md-and-changelog.md && grep -q 'retired by US1427' sdlc-studio/bugs/BG1278-bg1274-s-parity-test-fixture-names-the-retired.md && python3 -m pytest -q -p no:cacheprovider .claude/skills/sdlc-studio/scripts/tests/test_readiness.py::RenameTests
- **Verified:** yes (2026-12-08)

### AC4: The second-seat limit is stated as standing, not as waiting on stories closed Won't Implement

- **Given** `reference-sprint.md`'s second-seat line, which ends its limit with "until per-seat rounds (US1032, US1033) land", and D0693, which closed US1032 and US1033 Won't Implement
- **When** the clause is removed from the page (with a changelog fragment) and the stale `assertIn` is removed from `test_the_reference_states_the_single_sequence_limit`, whose other three assertions stay, and a new test reads the same line
- **Then** the new test finds the limit sentence with no "until ... land" clause and no US1032 or US1033, and `test_the_reference_states_the_single_sequence_limit` (stamped by BG1523 AC) still passes. Fails on: a reference page promising work the backlog has closed, pinned in place by a test
- **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_second_seat.py::SecondSeatLedgerLimitTests::test_the_limit_is_stated_as_standing
- **Verified:** yes (2026-12-08)

### AC5: The commit states the counts, and no stamp or behaviour is lost

- **Given** the 476 tests collected at HEAD in the seven touched test modules
- **When** the unit is committed
- **Then** the commit message states the collected count before and after for those modules (expected 476 to about 465: 13 deleted, 2 added), `verify_ac.py stamps --staged` (the stamps-staged lane) passes, and `tools/test-noise-baseline.json` is unchanged. Fails on: a prune whose size cannot be read from the commit, or one that raises the noise baseline
- **Verify:** shell git log -1 --format=%B 687e93f47 | grep -q '476 before, 466 after' && git diff --quiet 687e93f47^ 687e93f47 -- tools/test-noise-baseline.json && unset $(git rev-parse --local-env-vars) && d=$(mktemp -d) && trap 'rm -rf "$d"' EXIT && git clone -q --shared --no-checkout . "$d/w" && git -C "$d/w" checkout -q --detach 687e93f47 && git -C "$d/w" reset -q --soft HEAD^ && python3 .claude/skills/sdlc-studio/scripts/verify_ac.py stamps --staged --root "$d/w"
- **Verified:** yes (2026-12-08)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-06 | sdlc-studio | Created via `new` (deterministic) |
| 2026-12-06 | design pass | Groomed: 5 criteria over 14 named targets (1 double run, 10 exact duplicates, 2 deleted-module guards, 1 stale assertion). Affects drops test_verify_ac.py, test_loop_guard.py, test_lessons.py and test_repo_map.py (no exact duplicate found there; their shared-name tests pin separate entry points) and adds test_test_hygiene.py (the AC1 sweep), test_table_parsers.py (the keepers AC2 runs), test_validate.py and test_readiness.py (targets) and reference-sprint.md (AC4's stale clause). Points held at 3. |
| 2026-12-07 | orchestrator | Affects widened in-run: AC3 retires the Verify stamps in US0345, US0346 and BG1278 that name the two deleted rename guards, in the same commit (LC-015), and AC4's reference-sprint.md change carries changelog.d/US1427.md; the builder found neither in Affects |
| 2026-12-14 | orchestrator | BG1981: AC5's Verify now checks the prune commit 687e93f47 itself (its message states 476 before, 466 after, and it left tools/test-noise-baseline.json unchanged) instead of a standing ceiling of 432 tests on four modules, which later units outgrew (450 at 05fc28211) |
| 2026-12-16 | Dani Okafor | BG1997: AC5's Verify now also runs the stamps-staged lane on the prune itself: it clones the repo shared into a temp dir, checks out 687e93f47, soft-resets to its parent so the commit is staged, and runs `verify_ac.py stamps --staged` there, which exits 1 if a stamped selector is orphaned (restoring US0345's retired stamp reads 1 orphaned) |
