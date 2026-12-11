# BG1615: mutation.py run --edits counts an edit that does not compile as killed and exits 0, and silently ignores --format and --max-mutations

> **Status:** Fixed
> **Severity:** Low
> **Points:** 2
> **Affects:** .claude/skills/sdlc-studio/scripts/mutation.py, .claude/skills/sdlc-studio/scripts/tests/test_mutation_runner.py, changelog.d/BG1615.md
> **Evidence:** run eighteen, 2026-11-19: sdlc-studio/reviews/verdicts/US1200/5a0e5843e1c9-40b4aafd.txt
> **Created:** 2026-11-19
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** none open - raised outside a delivery batch, 2026-11-19T14:54:24Z

## Summary

Non-blocking findings from the mutation runner's qa review (run eighteen). An edit that leaves the file unable to compile or import makes the tests error, which the runner counts as killed, so a broken edit reads as a caught mutant. `--format` and `--max-mutations` are accepted in the edits mode and do nothing. The symlinked-directory guard and the `--scope`-alone dispatch have no test.

## Steps to Reproduce

Write an edits list whose replacement is a syntax error, run `mutation.py run --edits <list> --scope X`: the line reads killed and the command exits 0.

## Proposed Fix

Report an edit whose target no longer compiles as invalid, not killed; refuse or honour --format and --max-mutations in the edits mode; pin the symlink guard and the scope dispatch.

## Acceptance Criteria

- [ ] **AC1** Given an edits list whose replacement leaves a Python target unable to compile, when `mutation.py run --edits <list> --scope <id>` runs, then that entry's line and report row are not `killed` (an invalid or `error` result whose reason names the compile failure), its test is not run on the broken file, and the command exits 1. Fails on: the entry read as killed, or exit 0.
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_mutation_runner.py::MutationRunnerTests::test_an_edit_that_does_not_compile_is_reported_invalid_not_killed
  - **Verified:** yes (2026-12-11)
- [ ] **AC2** `mutation.py run --edits <list> --scope <id>` given `--format` or `--max-mutations` refuses in one stderr line naming the flag, exits 2 and runs nothing, as it already does for `--files`, `--since` and `--test`.
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_mutation_runner.py::MutationRunnerTests::test_format_and_max_mutations_are_refused_in_the_edits_mode
  - **Verified:** yes (2026-12-11)
- [ ] **AC3** An edit whose file is a symlink in the scratch copy is reported `not-applied` and never counted killed, and `mutation.py run --scope <id>` with no `--edits` is refused with exit 2; each is pinned by a test that fails if its guard is removed.
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_mutation_runner.py::MutationRunnerTests::test_a_symlinked_target_and_scope_without_edits_are_refused
  - **Verified:** yes (2026-12-11)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-11-19 | sdlc-studio | Filed |
| 2026-12-10 | orchestrator | Groomed: criteria with Verify lines |
