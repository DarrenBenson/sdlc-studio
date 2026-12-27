# BG2245: BG2228 did not converge in review: round 2 REJECT findings

> **Status:** Fixed
> **Severity:** Low
> **Points:** 5
> **Affects:** .claude/skills/sdlc-studio/scripts/lib/story_reach.py, .claude/skills/sdlc-studio/scripts/gate.py, .claude/skills/sdlc-studio/scripts/verify_ac.py, .claude/skills/sdlc-studio/help/gate.md, .claude/skills/sdlc-studio/reference-scripts-verify.md, .claude/skills/sdlc-studio/reference-config.md, .claude/skills/sdlc-studio/scripts/tests/test_story_reach.py, .claude/skills/sdlc-studio/scripts/tests/test_gate_changed_only_release.py, .claude/skills/sdlc-studio/scripts/tests/test_gate.py, .claude/skills/sdlc-studio/scripts/tests/test_verify_ac.py, tools/test-noise-baseline.json, changelog.d/BG2245.md
> **Origin:** gap (BG2228)
> **Created:** 2026-12-26
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01MAR010 - raised during the run, 2026-12-26T05:54:03Z

## Summary

BG2228 was rejected at round 2, the review cap, by Claude (qa), so it was carried as a known issue rather than reviewed again. Filed at Low rather than the carry's default Medium: the release bar (`review.blocking_priority`) bars Medium, and Low is the most severe level it allows. The findings still open: BLOCKING: [new] AC1 is still not met for an app named by the usual `module:attribute` string with no dot, `uvicorn.Config('main:app')`: main.py finds its routers with `pkgutil.iter_modules(routes.__path__)` and `import_module(f'{routes.__name__}.{m.name}')`, and a change to `routes/users.py` leaves the story out, `gate.py --release` says verify PASS and `--release --full` is red. `_modules` files `main` under `words` (a bare word) and `_reach`'s `add` drops the unknown of any file met only that way (story\_reach.py, `if not loose: why = why or reading.why`), so main.py's computed import and folder listing are read and then ignored. The same project with `'srv.main:app'` runs the story with the reason "it imports pkgutil", and a main.py that lists the folder with `Path(routes.__path__[0]).glob` misses in the same way. It contradicts help/gate.md, which says a test whose code can reach a computed import or a folder listing always runs; [gap] two guards can be removed with test\_story\_reach.py and test\_gate\_changed\_only\_release.py still green: the symlink and changed-folder test in `everything` (`here.is_symlink() or here.is_dir()`), and `doMock` in `_JS_LOADERS`; [gap] the page names as unseen "a library outside its list that loads project files by a rule of its own", which is honest, but the verdict of a run gives no hint of it, so a project on such a framework learns it only from help/gate.md

## Reach

- `.claude/skills/sdlc-studio/scripts/lib/story_reach.py`
- .claude/skills/sdlc-studio/scripts/gate.py
- `.claude/skills/sdlc-studio/scripts/verify_ac.py`
- .claude/skills/sdlc-studio/help/gate.md
- .claude/skills/sdlc-studio/reference-scripts-verify.md
- .claude/skills/sdlc-studio/reference-config.md
- `.claude/skills/sdlc-studio/scripts/tests/test_story_reach.py`
- `.claude/skills/sdlc-studio/scripts/tests/test_gate_changed_only_release.py`
- `.claude/skills/sdlc-studio/scripts/tests/test_gate.py`
- `.claude/skills/sdlc-studio/scripts/tests/test_verify_ac.py`
- tools/test-noise-baseline.json
- changelog.d/BG2228.md

## Steps to Reproduce

1. Read the round 2 REJECT of BG2228 in the verdict ledger.

## Proposed Fix

Fix each finding above, then deliver BG2228 again in a later run.

## Acceptance Criteria

- [ ] **AC1 (invariant)** Every finding the round 2 REJECT of BG2228 raised is closed on every path listed under Reach, not only where the reviewer saw it; each finding is its own criterion below
  - **Verify:** manual - the independent review of the redelivery re-checks every finding on every Reach path
- [ ] **AC2** The round 2 REJECT finding no longer holds: BLOCKING: [new] AC1 is still not met for an app named by the usual `module:attribute` string with no dot, `uvicorn.Config('main:app')`: main.py finds its routers with `pkgutil.iter_modules(routes.__path__)` and `import_module(f'{routes.__name__}.{m.name}')`, and a change to `routes/users.py` leaves the story out, `gate.py --release` says verify PASS and `--release --full` is red. `_modules` files `main` under `words` (a bare word) and `_reach`'s `add` drops the unknown of any file met only that way (story\_reach.py, `if not loose: why = why or reading.why`), so main.py's computed import and folder listing are read and then ignored. The same project with `'srv.main:app'` runs the story with the reason "it imports pkgutil", and a main.py that lists the folder with `Path(routes.__path__[0]).glob` misses in the same way. It contradicts help/gate.md, which says a test whose code can reach a computed import or a folder listing always runs
  - **Verify:** manual - the independent review of the redelivery re-checks this finding
- [ ] **AC3** The round 2 REJECT finding no longer holds: [gap] two guards can be removed with test\_story\_reach.py and test\_gate\_changed\_only\_release.py still green: the symlink and changed-folder test in `everything` (`here.is_symlink() or here.is_dir()`), and `doMock` in `_JS_LOADERS`
  - **Verify:** manual - the independent review of the redelivery re-checks this finding
- [ ] **AC4** The round 2 REJECT finding no longer holds: [gap] the page names as unseen "a library outside its list that loads project files by a rule of its own", which is honest, but the verdict of a run gives no hint of it, so a project on such a framework learns it only from help/gate.md
  - **Verify:** manual - the independent review of the redelivery re-checks this finding
- [ ] **AC5** BG2228 AC1 still passes: A story is left out of a changed-only verify only where the change cannot reach it, and it is left out whatever folder its tests sit in: a project with its tests in `tests/` gets the same scope as one with them in `tools/tests/`
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_gate_changed_only_release.py::ProjectLayoutTests::test_a_projects_own_test_folder_scopes_like_tools_tests
- [ ] **AC6** BG2228 AC2 still passes: With the skill installed inside a project, the skill's own tests are not taken for the project's: the untouched story is left out
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_gate_changed_only_release.py::ProjectLayoutTests::test_an_installed_skills_tests_are_not_the_projects_suites
- [ ] **AC7** BG2228 AC3 still passes: A story whose criteria are vitest or jest lines naming a file, or a pytest line with an option, is left out when the change does not reach that file through its imports, and run when it does
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_gate_changed_only_release.py::ProjectLayoutTests::test_a_vitest_jest_or_flagged_pytest_story_is_scoped_by_its_imports
- [ ] **AC8** BG2228 AC4 still passes: A run that left nothing out is recorded and reported as full, so `tag-check` does not refuse it for its mode
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_gate_changed_only_release.py::ProjectLayoutTests::test_a_run_that_left_nothing_out_is_recorded_as_full

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-26 | sdlc-studio | Filed |
