# BG2246: The changed-only gate leaves out nothing in three real TypeScript projects, because of how their Verify lines are written

> **Status:** Fixed
> **Parent:** CR0793
> **Severity:** Medium
> **Points:** 5
> **Affects:** .claude/skills/sdlc-studio/scripts/lib/story_reach.py, .claude/skills/sdlc-studio/scripts/verify_ac.py, .claude/skills/sdlc-studio/scripts/tests/test_story_reach.py, .claude/skills/sdlc-studio/scripts/tests/test_verify_vitest_named_line.py, .claude/skills/sdlc-studio/help/gate.md, .claude/skills/sdlc-studio/reference-config.md, .claude/skills/sdlc-studio/reference-verify.md, .claude/skills/sdlc-studio/reference-scripts-verify.md, changelog.d/BG2246.md, tools/test-noise-baseline.json
> **Origin:** gap (BG2228)
> **Evidence:** sdlc-studio/reviews/verdicts/BG2228/7786152fe37f-1a968216.txt
> **Distinct-from:** BG2228
> **Created:** 2026-12-26
> **Created-by:** sdlc-studio file
> **Raised-by:** Claude (v6.9 run 1); human; v1
> **Raised-in-batch:** RUN-01MAR010 - raised during the run, 2026-12-26T05:54:07Z

## Summary

BG2228 made the gate follow vitest and jest lines that name a file and a test. Three real vitest projects on this machine write them otherwise, so with one source file changed 0 of 824 stories were left out. In one, 165 of 168 stories have a line that gives only a test name (vitest "<name>") or runs an end-to-end script. In another, 417 of 593 stories have a criterion with no Verify line, and most vitest lines name a file with no -t. Ordinary code also makes a shared module unknown: a promise's resolve(), lastIndexOf('.') or a field named cwd. Nothing is missed, but these projects gain no time, and the pages do not say plainly that a line with no -t always runs.

The goal review at the close of run 1 (2026-12-27) added two points. The example that `reference-verify.md` gives for vitest, `vitest "submits form"`, is a form that saves nothing, so the page should show one that does. A `vitest <file>` line with no `-t` was red under the full gate in its throwaway project, so check first whether that form works at all.

## Reach

- `.claude/skills/sdlc-studio/scripts/lib/story_reach.py`

## Steps to Reproduce

1. In a vitest project whose criteria read vitest "<test name>" or shell npx vitest run <file>, record a green full verify. 2. Change one source file, commit and run gate.py --release. 3. Every story runs.

## Proposed Fix

Read a shell line that runs whole files as naming those files. Find the file of a name-only line by its title where one plain title matches, and leave it unknown otherwise. Treat a bare resolve() as the working folder only where it comes from path. Decide what a criterion with no Verify line should cost. Measure on real projects, not on fixtures.

## Acceptance Criteria

- [ ] **AC1 (invariant)** A story is left out only when a rule shows the change cannot reach any file its lines run or read. A line in a form no rule reads, and a file that starts a program or lists a folder, still runs the story
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_story_reach.py::RealProjectLineTests::test_a_line_no_rule_reads_still_runs_its_story
  - **Verified:** yes (2026-12-28)
- [ ] **AC2** `shell npx vitest run <file>` with no `-t` is scoped as the same line with `-t` is, also when it starts with `node_modules/.bin/vitest`, and so is a line that joins it with `&&` to `grep` or `test` over files it names in full. A change to a file such a `grep` or `test` reads runs the story
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_story_reach.py::RealProjectLineTests::test_whole_file_and_joined_lines_are_scoped_by_the_files_they_name
  - **Verified:** yes (2026-12-28)
- [ ] **AC3** A `vitest "<name>"` line keeps its meaning: run on its own it runs over the whole suite as it does today, and no rule guesses its file, so a changed-only run always runs its story
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_verify_vitest_named_line.py::NamedLineTests::test_a_name_only_line_runs_the_whole_suite_and_its_story_always_runs
  - **Verified:** yes (2026-12-28)
- [ ] **AC4** The verify lane answers many name-only lines from one run over the whole suite, selected by all their names, and whole-file lines from the batched run of the files named. Each line gets the verdict its own run gives, for a pass, a failure, a skip, a name nothing holds, a file that does not load, a title from a table and a configuration that sets `bail`; a line the shared run cannot settle runs on its own. The pages state the one limit, which lines naming a file and a test already have: a test that passes only after an earlier test
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_verify_vitest_named_line.py::NamedLineTests::test_the_shared_runs_answer_both_forms_as_a_run_alone_does
  - **Verified:** yes (2026-12-28)
- [ ] **AC5** A promise's `resolve()`, a string's `lastIndexOf('.')` and a field named `cwd` leave a module's reach known, where `path.resolve()`, a `resolve` taken from `path` and `process.cwd()` do not. A comment in a runner's configuration, and a `vite.config` in a folder the root configuration does not name, change nothing
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_story_reach.py::RealProjectModuleTests::test_ordinary_code_leaves_a_module_known
  - **Verified:** yes (2026-12-28)
- [ ] **AC6** `reference-verify.md`, `help/gate.md` and `reference-config.md` say which vitest forms are scoped and batched, that a criterion with no Verify line keeps the full verify red, and what still runs every story
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_story_reach.py::RealProjectLineTests::test_the_pages_state_the_forms_that_are_scoped
  - **Verified:** yes (2026-12-28)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-26 | Claude (v6.9 run 1) | Filed |
| 2026-12-27 | Claude (v6.9 run 2) | Groomed for v6.9 run 2 after reading three real projects again. AC1 is worded as BG2228 left the rule. What stops most stories being left out is not their lines: their tests start programs, list folders or share a set-up file that does, and no static rule can clear those. The time such a project loses goes on `vitest \"<name>\"` lines, each of which runs the whole suite, so AC3 and AC4 answer them from one run. A criterion with no Verify line keeps running, since a full verify is red with one and no green base can be recorded |
| 2026-12-27 | Claude (v6.9 run 2) | AC3 and AC4 corrected after review round 1. Finding a name's file by reading titles passed over tables, other file patterns and imported tests, so a line could pass where the whole suite failed. The name is left to vitest, and one shared run over the whole suite answers the lines |
