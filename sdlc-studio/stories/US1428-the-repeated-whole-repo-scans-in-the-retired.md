# US1428: The repeated whole-repo scans in the retired-feature test modules run once, beside the pre-commit lanes that already enforce them

> **Status:** Done
> **Risk-class:** elevated
> **Delivers:** CR0773
> **Created:** 2026-12-06
> **Created-by:** sdlc-studio new
> **Raised-by:** sdlc-studio; agent; v1
> **Affects:** .claude/skills/sdlc-studio/scripts/tests/test_lean_no_depth.py, .claude/skills/sdlc-studio/scripts/tests/test_lean_no_signoff_verbs.py, .claude/skills/sdlc-studio/scripts/tests/test_lean_no_repair_plan.py, .claude/skills/sdlc-studio/scripts/tests/test_lean_no_repair_ledger.py, .claude/skills/sdlc-studio/scripts/tests/test_lean_no_plan_review.py, .claude/skills/sdlc-studio/scripts/tests/test_lean_no_testplan_tooling.py, .claude/skills/sdlc-studio/scripts/tests/test_lean_one_verdict_ledger.py, .claude/skills/sdlc-studio/scripts/tests/test_lean_mutation_ledger_retired.py, .claude/skills/sdlc-studio/scripts/tests/test_lean_sign_seals_once.py, .claude/skills/sdlc-studio/scripts/tests/test_lean_brief_optional.py, .claude/skills/sdlc-studio/scripts/tests/test_lean_coverage_opt_in.py, .claude/skills/sdlc-studio/scripts/tests/test_lean_no_mutation_gates.py, .claude/skills/sdlc-studio/scripts/tests/test_lean_no_repair_mutation_gate.py, .claude/skills/sdlc-studio/scripts/tests/test_lean_no_test_plan_gate.py, .claude/skills/sdlc-studio/scripts/tests/test_lean_no_plan_phase.py, .claude/skills/sdlc-studio/scripts/tests/test_lean_no_two_role.py, .claude/skills/sdlc-studio/scripts/tests/test_lean_no_depth_gate.py, .claude/skills/sdlc-studio/scripts/tests/test_lean_retired_surface.py
> **Epic:** EP0403
> **Points:** 5
> **Persona:** Abena Osei

## User Story

**As a** Abena Osei
**I want** The repeated whole-repo scans in the retired-feature test modules run once, beside the pre-commit lanes that already enforce them
**So that** CR0773 is delivered by work that can be planned and checked

### Targets (measured by the design pass, 2026-12-06)

Seventeen `test_lean_*` modules each prove a v6 retirement, and most repeat up to three
whole-tree scans the others also run. Timed with `pytest --durations` at a load average of
about 12 to 24 on 8 cores, so read the figures as relative; seven modules were not timed.

1. **`docgen.py surface --check` on the real repository, 9 copies** (about 19 s together, with
   their page reads): `test_the_surface_names_no_retired_verb` in `test_lean_no_depth.py`,
   `test_lean_no_signoff_verbs.py`, `test_lean_no_repair_plan.py`, `test_lean_no_repair_ledger.py`,
   `test_lean_no_plan_review.py`, `test_lean_no_testplan_tooling.py`,
   `test_lean_one_verdict_ledger.py`, `test_lean_mutation_ledger_retired.py` and
   `test_lean_sign_seals_once.py`. The pre-commit `budgets` lane runs the same check on every
   commit that stages a skill script (BG1226).
2. **The stamp scan over every story, bug and request, 16 copies**: `test_no_stamp_names_a_deleted_test`
   in the 9 modules above (measured 52.7, 45.7, 30.4, 24.7, 18.6, 13.8, 8.4, 7.5 and 3.4 s) and in
   `test_lean_brief_optional.py`, `test_lean_coverage_opt_in.py`, `test_lean_no_mutation_gates.py`,
   `test_lean_no_repair_mutation_gate.py`, `test_lean_no_test_plan_gate.py`,
   `test_lean_no_plan_phase.py` and `test_lean_no_two_role.py`. The slowest derive the deleted
   nodes from `git diff` and `git show` since the commit that added their module, so their cost
   grows with history. The pre-commit `stamps-staged` lane refuses any commit whose staged test
   rename or deletion orphans a stamped selector.
3. **A sweep of every shipped script, 9 copies**: `test_nothing_imports_repair_plan` (27.2 s),
   `test_nothing_imports_plan_review` (25.1 s), `test_no_repair_plan_keys_are_read` (18.8 s), and
   the `SCRIPTS.rglob("*.py")` reads in `test_review_signoff_has_no_reader`,
   `test_the_evidence_ledger_is_frozen_and_unread`, `test_the_provenance_key_is_retired`,
   `test_the_cutoff_key_is_retired`, `test_no_test_plan_keys_are_read` and
   `test_lean_no_depth_gate.py`'s caller sweep. Each re-reads (and most re-parse) all of
   `scripts/` for one retired name.

Every node named above carries a story's `Verify:` stamp, so no node is deleted: each keeps its
cheap, module-specific assertions (the verb absent from the surface page, the deleted classes
absent from its edited modules, its own retired criteria in the D0259 form, the constant or
attribute gone), and only the whole-tree scan moves.

**Not in this story:** the five whole-repository `docgen.py surface --check` calls in feature
modules (`test_evidence_page.py`, `test_lean_tag_no_close_owed.py`, `test_solution_review_spend.py`,
`test_delegation_disclosure.py`, `test_solution_review_panel_brief.py`), which pin that a NEW verb
reached the page; and the dev-repo half of `test_lean_no_repair_ledger.py::RepairLedgerGoneTests::test_the_fingerprint_key_answers_only_historic_rows`
(270 s measured), which reads the whole verdict ledger and is US1429's backlog-record class.

## Acceptance Criteria

### AC1: The surface page is checked against the tree once, and each module keeps its own verb pins

- **Given** the nine `test_the_surface_names_no_retired_verb` tests, each running `docgen.py surface --check` over the real repository
- **When** a new `test_lean_retired_surface.py` runs the check once (in process, through `docgen.main`) beside one table of every retired verb the nine name, each absent from `reference-scripts-surface.md`, with each module's present-verb control kept as a row, and the nine drop their own `docgen.py` call while keeping their page reads
- **Then** none of the nine modules invokes `docgen.py`, the one check reports 0 drift, and a retired verb put back on the page fails the table. Fails on: the same whole-tree regeneration run nine times per suite, or a retired verb the page lists again
- **Verify:** shell ! grep -l '"docgen\.py"' .claude/skills/sdlc-studio/scripts/tests/test_lean_no_*.py .claude/skills/sdlc-studio/scripts/tests/test_lean_one_verdict_ledger.py .claude/skills/sdlc-studio/scripts/tests/test_lean_mutation_ledger_retired.py .claude/skills/sdlc-studio/scripts/tests/test_lean_sign_seals_once.py && python3 -m pytest -q -p no:cacheprovider .claude/skills/sdlc-studio/scripts/tests/test_lean_retired_surface.py::RetiredSurfaceTests::test_the_surface_page_has_no_drift_and_lists_no_retired_verb
- **Verified:** yes (2026-12-08)

### AC2: The shipped scripts are read once for every retired module, key and helper

- **Given** the nine shipped-script sweeps listed under Targets item 3, each reading all of `scripts/` (tests excluded) for one name
- **When** `test_lean_retired_surface.py` reads and parses each shipped script once and checks one table of retired names, each with the match the original sweep used (an import or a deferred load by name for `repair_plan` and `plan_review`; a string read for each retired config key, ledger path and helper), and the nine tests drop their sweep while keeping their other assertions
- **Then** no table row is found in any shipped script, a fixture script that imports `repair_plan` or reads a retired key is reported by path (the positive control, so the table can fail), and none of the 17 modules calls `rglob("*.py")` over `scripts/`. Fails on: a retired module, key or helper read again by a shipped script, or the same tree read nine times per suite
- **Verify:** shell ! grep -lE 'rglob\("\*\.py"\)' .claude/skills/sdlc-studio/scripts/tests/test_lean_no_*.py .claude/skills/sdlc-studio/scripts/tests/test_lean_one_verdict_ledger.py .claude/skills/sdlc-studio/scripts/tests/test_lean_brief_optional.py .claude/skills/sdlc-studio/scripts/tests/test_lean_coverage_opt_in.py && python3 -m pytest -q -p no:cacheprovider .claude/skills/sdlc-studio/scripts/tests/test_lean_retired_surface.py::RetiredSurfaceTests::test_no_shipped_script_reaches_a_retired_name
- **Verified:** yes (2026-12-08)

### AC3: The backlog's stamps are checked once, by AST and without git history

- **Given** the sixteen `test_no_stamp_names_a_deleted_test` tests, each walking every story, bug and request (and six deriving deleted nodes from `git diff` and `git show`)
- **When** `test_lean_retired_surface.py` walks the backlog once and checks every `Verified: yes` pytest selector that names one of the test modules those sixteen check today (node ids and `-k` selectors, read by AST with `verify_ac`'s selector reader), skipping outside the dev repository as they do, and the sixteen drop their walk while keeping their module-specific checks (deleted classes absent, their own criteria in the D0259 retired form)
- **Then** no stamped selector reaches only a node that no longer exists; a seeded `Verified: yes` criterion naming a deleted class, and one naming a deleted method through `-k`, are each reported in a fixture backlog while a live one is not (the controls the sixteen carry today, kept); and none of the sixteen modules globs the backlog's markdown. Fails on: a stamp left on a deleted test, or the backlog walked sixteen times per suite
- **Verify:** shell ! grep -lE 'r?glob\("\*\.md"\)' .claude/skills/sdlc-studio/scripts/tests/test_lean_no_*.py .claude/skills/sdlc-studio/scripts/tests/test_lean_one_verdict_ledger.py .claude/skills/sdlc-studio/scripts/tests/test_lean_mutation_ledger_retired.py .claude/skills/sdlc-studio/scripts/tests/test_lean_sign_seals_once.py .claude/skills/sdlc-studio/scripts/tests/test_lean_brief_optional.py .claude/skills/sdlc-studio/scripts/tests/test_lean_coverage_opt_in.py && python3 -m pytest -q -p no:cacheprovider .claude/skills/sdlc-studio/scripts/tests/test_lean_retired_surface.py::RetiredSurfaceTests::test_no_stamp_names_a_deleted_test
- **Verified:** yes (2026-12-08)

### AC4: Nothing a moved scan caught is lost, and the commit states the counts

- **Given** the docstring MUTANT of each test whose scan moved (for example "delete the module but keep a caller importing it", "leave any one criterion stamped on its deleted node", "retire the verbs without rerunning `docgen.py surface`")
- **When** each mutant is applied with `mutation.py run --edits` (or, for a repository-state mutant, applied to a scratch copy of the tree) before and after the move
- **Then** each is killed after the move by `test_lean_retired_surface.py` or by the module's kept assertions, the verdicts are recorded in the hand-in's mutants file, every node a `Verify:` line names still exists and passes, the commit states the collected test count of the 18 modules before and after (unchanged but for the new module's tests) and the summed duration before and after from US1426's durations if landed, and `tools/test-noise-baseline.json` is unchanged. Fails on: a consolidation that quietly stops catching what one copy caught, or a speed claim with no measured before and after
- **Verify:** shell git diff --quiet HEAD -- tools/test-noise-baseline.json && python3 -m pytest -q -p no:cacheprovider .claude/skills/sdlc-studio/scripts/tests/test_lean_retired_surface.py
- **Verified:** yes (2026-12-08)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-06 | sdlc-studio | Created via `new` (deterministic) |
| 2026-12-06 | design pass | Groomed: 4 criteria over 34 named scans in three kinds (9 surface checks, 16 stamp walks, 9 shipped-script sweeps), most timed. Affects adds the seven other modules carrying `test_no_stamp_names_a_deleted_test` and `test_lean_no_depth_gate.py` (one shipped sweep), so each kind runs once rather than once less; Points 3 to 5 for 18 modules, three consolidated checks with positive controls, and a mutation check per moved scan. No node is deleted, so no stamp is retired. |
